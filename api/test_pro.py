from intelligence import inspect,compare,retrieve
from data import SAMPLES
from test_http import run
import json
x=inspect('The system must allow exports. The system must not allow exports. The system must be secure. The chatbot answers customer questions.')
assert x['risk_queue'][0]['priority']=='P0'
assert x['risk_queue'][0]['evidence']==['R01','R02']
assert any(r['title']=='Data and privacy' and r['priority']=='P1' for r in x['risk_queue'])
assert any(r['title']=='AI evaluation' for r in x['risk_queue'])
assert retrieve('backup rollback recovery')[0]['id']=='PB-11'
assert retrieve('zzzzqqq')==[]
y=compare('Users can upload PDFs. The budget is 50000 rupees.','Users can upload PDFs. The budget is 80000 rupees. The system must be secure.')
assert len(y['unchanged'])==1
assert len(y['possible_revisions'])==1
assert len(y['added'])==1
assert compare('The system must be secure.','Customers can cancel bookings.')['removed']
assert all(r['source_id'] in {q['id'] for q in x['requirements']} for r in x['draft_acceptance'])
assert all(g['id'].startswith('PB-') for r in x['risk_queue'] for g in r['guidance'])
print('Pro feature assertions: 12 passed')
run()
with open('pro_example.json','w') as f:json.dump(inspect(SAMPLES['AI support assistant']),f,indent=2)
with open('change_example.json','w') as f:json.dump(y,f,indent=2)
