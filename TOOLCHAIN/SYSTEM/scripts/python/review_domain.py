"""Receipts from test projects never authorize production projects or dispatches."""
from contextvars import ContextVar
from pathlib import Path
ACTIVE_TEST=ContextVar('ledger_maintenance_test_root',default=None)
def check_project(root,c):
 domain=c.get('execution_domain','PRODUCTION')
 if domain!='PRODUCTION' and (not domain.startswith('TEST_ONLY:') or ACTIVE_TEST.get()!=str(Path(root).resolve())):raise ValueError('TEST-ONLY project rejected by production execution gates')
def check_receipt(root,c,d):
 expected=c.get('execution_domain','PRODUCTION');actual=d.get('execution_domain','PRODUCTION')
 if actual!=expected:raise ValueError('TEST-ONLY receipt/domain cannot authorize a production project')
 check_project(root,c)
 if d.get('test_only') and expected=='PRODUCTION':raise ValueError('TEST-ONLY receipt rejected by production gates')
