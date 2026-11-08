#!/usr/bin/env python3
"""Check a provider's model metadata once; never generate or transcribe."""
import argparse
import json
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'TOOLCHAIN/SYSTEM/scripts/python'))
from audioflow import providers as P
from audioflow.core import Blocked

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('provider',choices=['gemini','groq'])
    ap.add_argument('--model',required=True,help='Expected model ID (no credentials on command line)')
    args=ap.parse_args(argv)
    env_name={'gemini':'GEMINI_API_KEY','groq':'GROQ_API_KEY'}[args.provider]
    key=os.environ.get(env_name,'')
    statuses=[]
    try:
        with P.capture_http_status(statuses.append):
            raw=P.models_list(args.provider,key)
        doc=json.loads(raw)
        rows=doc.get('models' if args.provider=='gemini' else 'data')
        if not isinstance(rows,list):raise Blocked('Invalid models-list response')
        names=[row.get('name' if args.provider=='gemini' else 'id') for row in rows if isinstance(row,dict)]
        expected=('models/' if args.provider=='gemini' else '')+args.model
        print(json.dumps({'provider':args.provider,'http_status':statuses[-1] if statuses else None,
                          'model_on_first_page':expected in names,
                          'next_page':bool(doc.get('nextPageToken'))}))
        return 0
    except P.ProviderHTTPFailure as e:
        print('HTTP '+str(e.code),file=sys.stderr)
        print('Identifying response headers: '+json.dumps(e.response_headers,ensure_ascii=False),file=sys.stderr)
        print('Verbatim provider body:',file=sys.stderr)
        sys.stderr.write(e.provider_message)
        if not e.provider_message.endswith('\n'):sys.stderr.write('\n')
        return 1
    except (Blocked,ValueError,TypeError) as e:
        print(str(e),file=sys.stderr)
        return 1

if __name__=='__main__':sys.exit(main())
