"""Offline owner-provenance intake and full research-package gate regression tests."""
import copy
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'tests'), str(ROOT/'SYSTEM/scripts/python')]
import research_bridge as B
import research_stage as S
import front_research as F
import owner_state as O
from test_research_bridge import fixture, payload
import test_owner_subtitle_stop_v16 as subtitle_fixture

class OwnerTranscriptIntake(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'LEDGER_OWNER_STATE':'SYNTHETIC_UNREAD'})
        self.state = patch.object(O, 'session_state', return_value={'head_sha256':'0'*64,'cumulative_api_calls':0})
        self.env.start(); self.state.start(); self.addCleanup(self.env.stop); self.addCleanup(self.state.stop)
        self.f = fixture()
        self.files = payload(self.f)
        self.audit = self.f['record']['youtube_audit']
        self.v = self.audit['videos'][0]
        self.record = {'video_id': self.v['video_id'], 'video_url': self.v['url'], 'title':self.v['title'],
                       'retrieval_method':'owner copied from YouTube Show transcript', 'date':'2026-01-01',
                       'transcript_file':self.v['transcript']['evidence']['file'], 'sha256':self.v['transcript']['evidence']['sha256']}
        self.provenance = {'schema':'ledger.owner-transcript-provenance.v1','run_key':self.f['key'],
                           'origin':'owner_supplied','transcripts':[self.record]}
    def manifest(self, fs):
        head=('Run Key: '+self.f['key']+'\nTranscript coverage: 1/1\nTranscript gate: COMPLETE\n'
              'Transcript origin: owner_supplied\nResearch bridge: '+B.SCHEMA+'\nSelection policy: '+B.SELECTION_POLICY+'\n'
              '| file | role | stage | sha256 |\n|---|---|---|---|\n')
        for name, raw in fs.items():
            if name != 'HANDOFF_README.md':head+='| '+name+' | test | pack | '+B.digest(raw)+' |\n'
        fs['HANDOFF_README.md']=(head+'| HANDOFF_README.md | test | pack | self |\n').encode()
    def owner_files(self):
        fs=copy.deepcopy(self.files)
        del fs['native/transcript_gate.json'];del fs['native/TRANSCRIPT_PROVENANCE.json']
        fs[B.OWNER_TRANSCRIPT_PROVENANCE]=json.dumps(self.provenance).encode()
        fs[self.f['names']['validation']]+=b'Transcript origin: owner_supplied\n'
        self.manifest(fs);return fs
    def test_owner_provenance_accepted_in_complete_pack_and_reported(self):
        d=B.inspect_payload(self.owner_files())
        self.assertEqual(d['transcript_origin'],'owner_supplied')
        self.assertEqual(d['transcript_evidence']['transcripts'][0],self.record)
        self.assertIsNone(d['native_transfer']);self.assertFalse(d['production_authorized'])
    def test_each_required_field_missing_is_rejected(self):
        for key in list(self.record):
            with self.subTest(field=key):
                p=copy.deepcopy(self.provenance);del p['transcripts'][0][key]
                fs=self.owner_files();fs[B.OWNER_TRANSCRIPT_PROVENANCE]=json.dumps(p).encode()
                with self.assertRaises((ValueError,KeyError)):B.inspect_payload(fs)
    def test_missing_top_level_provenance_rejected(self):
        for key in ('schema','run_key','origin','transcripts'):
            with self.subTest(field=key):
                p=copy.deepcopy(self.provenance);del p[key];fs=self.owner_files();fs[B.OWNER_TRANSCRIPT_PROVENANCE]=json.dumps(p).encode()
                with self.assertRaises(ValueError):B.inspect_payload(fs)
    def test_wrong_or_missing_transcript_hash_rejected(self):
        fs=self.owner_files();p=copy.deepcopy(self.provenance);p['transcripts'][0]['sha256']='0'*64;fs[B.OWNER_TRANSCRIPT_PROVENANCE]=json.dumps(p).encode()
        with self.assertRaisesRegex(ValueError,'bytes/provenance mismatch'):B.inspect_payload(fs)
    def test_wrong_video_metadata_or_date_rejected(self):
        for key,value in [('video_url','https://example.org/'),('title','Wrong'),('date','not a date'),('retrieval_method','')]:
            with self.subTest(field=key):
                fs=self.owner_files();p=copy.deepcopy(self.provenance);p['transcripts'][0][key]=value;fs[B.OWNER_TRANSCRIPT_PROVENANCE]=json.dumps(p).encode()
                with self.assertRaises(ValueError):B.inspect_payload(fs)
    def test_changed_transcript_bytes_fail_original_youtube_gate(self):
        fs=self.owner_files();fs[self.record['transcript_file']]+=b' changed'
        with self.assertRaisesRegex(ValueError,'Changed research evidence'):B.inspect_payload(fs)
    def test_owner_route_cannot_include_native_evidence(self):
        fs=self.owner_files();fs['native/transcript_gate.json']=self.files['native/transcript_gate.json'];fs['native/TRANSCRIPT_PROVENANCE.json']=self.files['native/TRANSCRIPT_PROVENANCE.json']
        with self.assertRaisesRegex(ValueError,'cannot also be claimed as native'):B.inspect_payload(fs)
    def test_owner_source_explicitly_claimed_as_native_fails(self):
        fs=copy.deepcopy(self.files);name='native/TRANSCRIPT_PROVENANCE.json';p=json.loads(fs[name]);p['origin']='native_collection';fs[name]=json.dumps(p).encode()
        with self.assertRaisesRegex(ValueError,'cannot be labelled native collection'):B.inspect_payload(fs)
    def test_native_collection_explicit_owner_origin_fails(self):
        fs=copy.deepcopy(self.files);name='native/TRANSCRIPT_PROVENANCE.json';p=json.loads(fs[name]);p['origin']='owner_supplied';fs[name]=json.dumps(p).encode()
        with self.assertRaisesRegex(ValueError,'cannot be labelled native collection'):B.inspect_payload(fs)
    def test_legacy_native_path_unchanged_without_new_declaration(self):
        d=B.inspect_payload(self.files)
        self.assertEqual(d['native_transfer']['status'],'NATIVE_BYTES_AND_HANDOFF_CONSISTENT')
        self.assertEqual(d['transcript_origin'],'legacy_native_transfer_origin_unspecified')
    def test_no_provenance_does_not_open_gate(self):
        fs=self.owner_files();del fs[B.OWNER_TRANSCRIPT_PROVENANCE]
        with self.assertRaisesRegex(ValueError,'Native transcript gate'):B.inspect_payload(fs)
    def test_downstream_report_must_show_owner_origin(self):
        fs=self.owner_files();fs[self.f['names']['validation']]=fs[self.f['names']['validation']].replace(b'Transcript origin: owner_supplied\n',b'')
        with self.assertRaisesRegex(ValueError,'Transcript origin'):B.inspect_payload(fs)
    def test_real_intake_command_binds_selected_owner_bytes(self):
        helper=subtitle_fixture.OwnerSubtitleStop('runTest');helper.setUp();self.addCleanup(helper.doCleanups);helper.ready()
        (helper.root/'PROJECT.json').write_text(json.dumps({'run_key':self.f['key']}))
        d=S.owner_provenance(helper.root,'brief.md','2026-01-01','owner copied from YouTube Show transcript')
        self.assertEqual(d['status'],'RECORDED');self.assertEqual(d['transcript_evidence']['origin'],'owner_supplied')
        first=(helper.root/B.OWNER_TRANSCRIPT_PROVENANCE).read_bytes()
        S.owner_provenance(helper.root,'brief.md','2026-01-01','owner copied from YouTube Show transcript')
        self.assertEqual(first,(helper.root/B.OWNER_TRANSCRIPT_PROVENANCE).read_bytes())
        with self.assertRaisesRegex(ValueError,'differs'):S.owner_provenance(helper.root,'brief.md','2026-01-02','owner copied from YouTube Show transcript')
    def test_known_supply_date_and_owner_stated_unknown_download(self):
        helper=subtitle_fixture.OwnerSubtitleStop('runTest');helper.setUp();self.addCleanup(helper.doCleanups);helper.ready()
        (helper.root/'PROJECT.json').write_text(json.dumps({'run_key':self.f['key']}))
        d=S.owner_provenance(helper.root,'brief.md','2026-01-01','owner used a personal script',original_download_date='unknown (owner-stated)')
        row=json.loads((helper.root/B.OWNER_TRANSCRIPT_PROVENANCE).read_text())['transcripts'][0]
        self.assertEqual(row['supply_date'],'2026-01-01')
        self.assertEqual(row['original_download_date'],'unknown (owner-stated)')
        self.assertNotIn('date',row)
        self.assertEqual(d['transcript_evidence']['transcripts'][0],row)
    def test_explicit_dates_validate_without_weakening_other_gates(self):
        p=copy.deepcopy(self.provenance);row=p['transcripts'][0]
        row['supply_date']=row.pop('date');row['original_download_date']='unknown (owner-stated)'
        def inspect(document):
            fs=self.owner_files();fs[B.OWNER_TRANSCRIPT_PROVENANCE]=json.dumps(document).encode();self.manifest(fs)
            return B.inspect_payload(fs)
        self.assertEqual(inspect(p)['transcript_evidence']['transcripts'][0]['original_download_date'],'unknown (owner-stated)')
        for value in (None,'2025-12-31'):
            row['original_download_date']=value;inspect(p)
        for value in ('unknown','2025-02-30',42):
            row['original_download_date']=value
            with self.subTest(download=value), self.assertRaises(ValueError):inspect(p)
        row['original_download_date']='unknown (owner-stated)';row['supply_date']='not a date'
        with self.assertRaises(ValueError):inspect(p)
        del row['original_download_date']
        with self.assertRaises(ValueError):inspect(p)
    def test_provenance_help_distinguishes_supply_and_download_dates(self):
        output=io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as stopped:
            S.main(['owner-provenance','--help'])
        self.assertEqual(stopped.exception.code,0)
        help_text=' '.join(output.getvalue().split())
        for value in ('--supply-date','--date','--original-download-date','NOT the original download date','unknown (owner-stated)'):
            self.assertIn(value,help_text)
    def test_bound_owner_pack_is_not_reported_as_native(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); pack=root/'pack.zip'
            with zipfile.ZipFile(pack,'w') as z:
                z.writestr('Episode_Claim_Ledger_test_E1.csv','claim_id,claim,evidence_status,limitations,source_refs,source_urls,source_locator\nC1,Test,SUPPORTED,Limited,S1,https://example.org,Page 1\n')
            claim={'claim_id':'C1','text':'Test','evidence_status':'SUPPORTED','limitations':'Limited','source':{'refs':['S1'],'urls':['https://example.org'],'locator':'Page 1'}}
            project={'run_key':self.f['key'],'front_ledger':{'sha256':'0'*64}}
            with patch.object(B,'inspect_pack',return_value={'transcript_origin':'owner_supplied'}), patch('front_text.ledger',return_value={'claims':[claim]}), patch.object(F,'project',return_value=project), patch.object(F,'publish_dir'), patch.object(F,'atomic'), patch('front_safety.finish_stage',side_effect=lambda root,stage,value:value):
                result=F.bind(root,pack)
            self.assertEqual(result['status'],'VERIFIED_OWNER_TRANSCRIPT_RESEARCH')
            self.assertEqual(result['transcript_origin'],'owner_supplied')
    def test_other_research_gate_still_blocks_missing_topic_check(self):
        fs=self.owner_files();del fs['evidence/topic_check/topic_check.csv'];self.manifest(fs)
        with self.assertRaises(ValueError):B.inspect_payload(fs)

if __name__=='__main__':unittest.main()
