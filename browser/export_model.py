import json
from engine import model,CHECKS,AI_CHECKS,CLOUD_CHECKS,AMB
from data import SAMPLES,TEST
from pathlib import Path
m=model(); vec=m.named_steps['features'].transformer_list; lr=m.named_steps['classifier']; blocks=[]; offset=0
for name,v in vec:
    n=len(v.vocabulary_); blocks.append({'name':name,'vocab':{k:int(i) for k,i in v.vocabulary_.items()},'idf':v.idf_.tolist(),'offset':offset}); offset+=n
payload={'blocks':blocks,'weights':lr.coef_.tolist(),'bias':lr.intercept_.tolist(),'labels':lr.classes_.tolist(),'samples':SAMPLES,'checks':{k:[v[0].replace('(?i)',''),v[1]] for k,v in CHECKS.items()},'aiChecks':AI_CHECKS,'cloudChecks':CLOUD_CHECKS,'ambiguities':AMB,'test':TEST}
Path(__file__).with_name('model.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')))
