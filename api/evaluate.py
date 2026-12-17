import json
from pathlib import Path
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from data import TEST, TRAIN, SAMPLES
from engine import model, analyze, LABELS

def run():
    x,y=zip(*TEST); m=model(); pred=m.predict(x); scores=m.predict_proba(x).max(axis=1)
    accepted=[i for i,s in enumerate(scores) if s>=.45]
    result={'training_examples':sum(map(len,TRAIN.values())),'test_examples':len(x),'accuracy':accuracy_score(y,pred),'macro_f1':f1_score(y,pred,average='macro'),'accepted':len(accepted),'accepted_accuracy':sum(pred[i]==y[i] for i in accepted)/len(accepted) if accepted else None,'labels':LABELS,'confusion_matrix':confusion_matrix(y,pred,labels=LABELS).tolist(),'classification_report':classification_report(y,pred,output_dict=True,zero_division=0),'test_predictions':[{'text':s,'expected':t,'predicted':str(p),'score':round(float(c),3)} for s,t,p,c in zip(x,y,pred,scores)]}
    a=analyze(SAMPLES['AI support assistant']); b=analyze('The system must store records. The system must not store records. The system should be fast.');
    assert any(c['topic']=='Budget' and c['status']=='Not detected' for c in a['coverage'])
    assert any(c['topic']=='AI grounding and fallback' and c['status']=='Mentioned' for c in a['coverage'])
    assert any(f['term']=='accurate' for f in a['ambiguities'])
    assert len(b['conflicts'])==1 and b['conflicts'][0]['evidence']==['R01','R02']
    assert any(f['term']=='fast' for f in b['ambiguities'])
    assert analyze('The budget is 10000 rupees.')['coverage_percent']>0
    try: analyze(' ')
    except ValueError: pass
    else: raise AssertionError('Blank input accepted')
    result['functional_checks_passed']=7
    Path(__file__).with_name('evaluation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    Path(__file__).with_name('sample_output.json').write_text(json.dumps(a,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('test_predictions','classification_report')},indent=2))
if __name__=='__main__': run()
