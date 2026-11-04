"""Single owner-pipeline shot identity; consumers read the same scanner contract."""
from pathlib import Path
import json,re

def contract_path():
 here=Path(__file__).resolve().parent
 candidates=[here/'tools/shot-identity.json',here.parents[1]/'runtime/production/tools/shot-identity.json']
 for path in candidates:
  if path.is_file():return path
 raise FileNotFoundError('Canonical shot-identity.json missing')
SPEC=json.loads(contract_path().read_text())
PATTERN=SPEC['pattern']
def valid(value):return isinstance(value,str) and re.fullmatch(PATTERN,value) is not None
def require(value):
 if not valid(value):raise ValueError('Canonical B<n>_C<n> shot ID required: '+str(value))
 return value
