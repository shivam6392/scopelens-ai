"""Evidence-first discovery, retrieval and version comparison. No external model calls."""
from functools import lru_cache
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from engine import analyze

# Authored demonstration guidance, not actual Cynbit policies or project records.
PLAYBOOKS = [
('PB-01','Business objective','Outcome and baseline','Define a measurable success metric, its current baseline, and a person responsible for measurement.'),
('PB-02','Users and roles','Role permissions','List user roles and permitted actions; test allowed and forbidden operations for each role.'),
('PB-03','Budget','Commercial constraints','Confirm approved implementation and recurring cost ceilings; do not infer a quotation.'),
('PB-04','Delivery timeline','Delivery gates','Confirm milestone dates, dependencies, review windows and what is excluded from the first release.'),
('PB-05','Integrations','Integration contract','Confirm API ownership, sandbox credentials, payload format, rate limits, failure handling and integration tests.'),
('PB-06','Data and privacy','Data handling','Agree on data inventory, access permissions, retention, deletion, encryption and permitted processors.'),
('PB-07','Measurable quality','Performance and quality','Specify target metric, numerical threshold, workload, environment and measurement procedure.'),
('PB-08','Acceptance and ownership','Acceptance gates','Name the approver and agree on acceptance tests, sign-off process and change-control rules.'),
('PB-09','AI grounding and fallback','Grounded AI','Identify approved knowledge sources, evidence citation format, abstention and escalation to a human.'),
('PB-10','AI evaluation','Model evaluation','Agree on held-out evaluation data, precision/recall or task success metrics, and failure review.'),
('PB-11','Recovery and migration','Migration safety','Specify backup, rollback, recovery time and recovery point objectives; rehearse restore before cutover.'),
]
@lru_cache(maxsize=1)
def corpus():
    v=TfidfVectorizer(ngram_range=(1,2),stop_words='english'); x=v.fit_transform([' '.join(p[1:]) for p in PLAYBOOKS]);return v,x

def retrieve(query,limit=3):
    v,x=corpus(); scores=cosine_similarity(v.transform([query]),x)[0]
    return [{'id':PLAYBOOKS[i][0],'title':PLAYBOOKS[i][2],'guidance':PLAYBOOKS[i][3],'similarity':round(float(scores[i]),3)} for i in sorted(range(len(scores)),key=lambda i:(-scores[i],i))[:limit] if scores[i]>0]

CRITICAL={'Data and privacy','AI grounding and fallback','AI evaluation','Acceptance and ownership','Recovery and migration'}
def inspect(text):
    d=analyze(text); risks=[]
    for c in d['conflicts']:
        risks.append(dict(priority='P0',kind='Conflict',title=c['issue'],evidence=c['evidence'],action='Ask the owner to choose the intended behavior.',guidance=[]))
    for c in d['coverage']:
        if c['status']=='Not detected':
            risks.append(dict(priority='P1' if c['topic'] in CRITICAL else 'P2',kind='Discovery gap',title=c['topic'],evidence=[],action=c['question'],guidance=retrieve(c['topic']+' '+c['question'],1)))
    for a in d['ambiguities']:
        risks.append(dict(priority='P1' if a['term'] in ('secure','accurate','reliable') else 'P2',kind='Ambiguity',title=a['term'],evidence=[a['id']],action=a['suggestion'],guidance=retrieve(a['suggestion'],1)))
    for r in d['requirements']:
        if r['type']=='Needs review': risks.append(dict(priority='P2',kind='Model abstention',title='Uncertain classification',evidence=[r['id']],action='Confirm the statement category with an analyst.',guidance=[]))
    risks.sort(key=lambda r:r['priority']);d['risk_queue']=risks
    d['review_status']='Resolve critical conflicts' if any(r['priority']=='P0' for r in risks) else 'Clarification required' if risks else 'Manual sign-off required'
    d['playbook_matches']=retrieve(text)
    d['draft_acceptance']=[{'source_id':r['id'],'source':r['statement'],'draft':'Demonstrate the stated behavior or measure the stated target in an agreed test environment. Confirm preconditions, expected result and approver with the client.'} for r in d['requirements'] if r['type'] in ('Feature','Quality')]
    return d

def compare(before,after):
    a=inspect(before);b=inspect(after)
    old=a['requirements'];new=b['requirements']; used=set(); unchanged=[];possible=[];removed=[]
    for r in old:
        same=next((j for j,n in enumerate(new) if j not in used and n['statement'].strip().lower()==r['statement'].strip().lower()),None)
        if same is not None: used.add(same);unchanged.append({'before':r,'after':new[same]})
        else:removed.append(r)
    added=[n for j,n in enumerate(new) if j not in used]
    if removed and added:
        texts=[r['statement'] for r in removed+added]; X=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4)).fit_transform(texts)
        sims=cosine_similarity(X[:len(removed)],X[len(removed):]); pairs=sorted([(float(sims[i,j]),i,j) for i in range(len(removed)) for j in range(len(added))],reverse=True);oi=set();nj=set()
        for score,i,j in pairs:
            if score<.42: break
            if i in oi or j in nj:continue
            oi.add(i);nj.add(j);possible.append({'before':removed[i],'after':added[j],'similarity':round(score,3),'review':'Possible revision; confirm semantic impact.'})
        removed=[r for i,r in enumerate(removed) if i not in oi];added=[r for j,r in enumerate(added) if j not in nj]
    return {'unchanged':unchanged,'possible_revisions':possible,'added':added,'removed':removed,'previous_risks':len(a['risk_queue']),'current_risks':len(b['risk_queue']),'note':'Lexical candidates only. No automatic acceptance, effort estimate, or change approval.'}
