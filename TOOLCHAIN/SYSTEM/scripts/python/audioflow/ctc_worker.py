"""Opt-in isolated CPU acoustic worker. One forward call; local weights only.

Invoked only by ctc_audio after exact plan consent. No CTC or production approval here.
"""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import socket
import sys
import traceback
import wave


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
    return h.hexdigest()


def write(path,value):
    with Path(path).open('x') as f:json.dump(value,f,indent=2,allow_nan=False);f.write('\n')


def require(condition,message):
    if not condition:raise RuntimeError(message)


def no_network(*args,**kwargs):raise RuntimeError('Network prohibited in local acoustic worker')


def main(job_path):
    job=json.loads(Path(job_path).read_text());out=Path(job['output_directory'])
    status={'status':'STARTED','acoustic_forward_calls':0,'alignment_status':'UNVERIFIED',
            'production_ready':False,'publish_ready':False}
    def check_bindings():
        for key,record in job['bindings'].items():
            require(digest(record['path'])==record['sha256'],'Changed worker binding: '+key)
    try:
        # Existing lock is an interrupted/finished operation, never an implicit retry.
        with (out/'worker.started.lock').open('x') as f:f.write(digest(__file__)+'\n')
        check_bindings()
        installed={d.metadata['Name']:d.version for d in importlib.metadata.distributions()}
        require(installed==job['environment_packages'],'Environment distributions changed')
        require(sys.executable==job['python_executable'],'Unexpected Python executable')
        socket.socket.connect=no_network;socket.socket.connect_ex=no_network;socket.create_connection=no_network
        import torch
        import torchaudio
        from torchaudio.pipelines._wav2vec2 import utils
        require(torch.__version__==job['torch_version'] and torchaudio.__version__==job['torchaudio_version'],'Optional worker pins changed')
        require(job['bundle']=='WAV2VEC2_ASR_BASE_960H','Unsupported explicitly prepared bundle')
        bundle=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
        require(bundle.sample_rate==job['sample_rate_hz'],'Model input rate changed')
        require(list(bundle.get_labels())==job['expected_labels'],'Model vocabulary changed')
        with wave.open(job['analytical_file'],'rb') as w:
            require((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,job['sample_rate_hz'],job['input_samples']),'Analytical WAV changed')
            pcm=bytearray(w.readframes(w.getnframes()))
        require(sys.byteorder=='little','Unsupported host byte order')
        waveform=torch.frombuffer(pcm,dtype=torch.int16).to(torch.float32).div(32768).unsqueeze(0)
        require(torch.isfinite(waveform).all().item(),'Non-finite waveform')
        torch.set_num_threads(job['threads']);torch.set_num_interop_threads(1)
        torch.manual_seed(0);torch.use_deterministic_algorithms(True)
        model=utils._get_model(bundle._model_type,bundle._params)
        weights=torch.load(job['checkpoint_file'],map_location='cpu',weights_only=True)
        if bundle._remove_aux_axis:utils._remove_aux_axes(weights,bundle._remove_aux_axis)
        model.load_state_dict(weights,strict=True);del weights
        if bundle._normalize_waveform:model=utils._extend_model(model,normalize_waveform=True)
        model.eval()
        stride,rf,expected=1,1,job['input_samples']
        for _,kernel,step in bundle._params['extractor_conv_layer_config']:
            rf+=(kernel-1)*stride;stride*=step;expected=(expected-kernel)//step+1
        require(expected<=job['maximum_frames'],'Model geometry exceeds approved frame bound')
        # Exactly one forward call; retain emissions before any comparison or alignment.
        status['acoustic_forward_calls']=1
        write(out/'inference.started.json',status)
        with torch.inference_mode():
            logits,lengths=model(waveform,torch.tensor([job['input_samples']],dtype=torch.int64))
            log_probs=logits.log_softmax(-1)
        torch.save({'logits':logits,'log_probs':log_probs,'output_lengths':lengths,
                    'labels':list(bundle.get_labels()),'sample_rate_hz':job['sample_rate_hz'],
                    'stride_samples':stride,'receptive_field_samples':rf},out/'acoustic_emissions.pt')
        require(list(logits.shape)==[1,expected,len(bundle.get_labels())] and torch.isfinite(log_probs).all().item(),'Invalid model emissions; raw tensors retained')
        write(out/'acoustic_emissions.json',{'logits':logits[0].tolist(),'log_probs':log_probs[0].tolist(),
              'labels':list(bundle.get_labels()),'input_samples':job['input_samples'],
              'sample_rate_hz':job['sample_rate_hz'],'stride_samples':stride,'receptive_field_samples':rf,
              'output_lengths':lengths.tolist(),'shape':list(logits.shape)})
        check_bindings()
        status.update(status='SUCCESS',acoustic_frames=expected,model_identity={'bundle':job['bundle'],
                      'checkpoint_sha256':job['bindings']['checkpoint']['sha256'],
                      'torch':torch.__version__,'torchaudio':torchaudio.__version__},
                      worker_sha256=digest(__file__),job_sha256=digest(job_path),
                      network_enabled=False,numpy_used=False)
        write(out/'worker.result.json',status)
        return 0
    except Exception as exc:
        status.update(status='FAILURE_STOPPED_NO_RETRY',error_type=type(exc).__name__,error=str(exc))
        write(out/'worker.failure.json',status);traceback.print_exc();return 1


if __name__=='__main__':sys.exit(main(sys.argv[1]))
