"""ScopeLens: local NLP classifier + evidence-based discovery checks."""
import re, json, sys
from functools import lru_cache
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from data import TRAIN, SAMPLES

LABELS = list(TRAIN)
@lru_cache(maxsize=1)
def model():
    texts, labels = zip(*[(s,k) for k,rows in TRAIN.items() for s in rows])
    pipe = Pipeline([('features',FeatureUnion([
        ('word',TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)),
        ('char',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True))])),
        ('classifier',LogisticRegression(C=8,max_iter=1000,random_state=42))])
    return pipe.fit(texts,labels)

CHECKS = {
'Business objective': (r'\b(goal|objective|purpose|reduce|increase|improve)\b','What business outcome should improve, and how will it be measured?'),
'Users and roles': (r'\b(users?|customers?|admins?|administrators?|tenants?|staff|agents?|managers?|students?|members?)\b','Who will use the solution and what permissions should each role have?'),
'Budget': (r'\b(budget|rupees|inr|cost ceiling|funding)\b|₹','What is the approved implementation and operating budget?'),
'Delivery timeline': (r'\b(deadline|delivery date|launch date|\d+\s*weeks?|\w+ weeks|\d+\s*months?|delivery deadline)\b','What is the target launch date and milestone schedule?'),
'Integrations': (r'\b(api|apis|crm|gateway|integration|integrations|webhook|sync|sso)\b','Which existing systems, APIs and authentication methods must be integrated?'),
'Data and privacy': (r'\b(retention|privacy|consent|encryption|encrypted|encrypt|gdpr|dpdp|personal data|data residency)\b','What data is processed, who may access it, and what retention and consent rules apply?'),
'Measurable quality': (r'\b\d+(?:\.\d+)?\s*(?:%|percent|seconds?|milliseconds?|ms|concurrent users|requests per minute)\b|\d+(?:\.\d+)?\s*%','What measurable latency, availability, accessibility or model quality thresholds apply?'),
'Acceptance and ownership': (r'\b(acceptance criteria|sign.off|product owner|uat|acceptance test|acceptance tests)\b','Who approves delivery and what acceptance tests must pass?'),
}
AI_CHECKS = {
'AI grounding and fallback': (r'\b(knowledge base|grounding|fallback|human review|human handoff|escalate|escalation)\b','What approved knowledge sources and human fallback should the AI use?'),
'AI evaluation': (r'\b(recall|precision|f1|evaluation dataset|test set|groundedness|accuracy target)\b','Which evaluation dataset and quality thresholds define a successful AI system?')}
CLOUD_CHECKS = {'Recovery and migration': (r'\b(rollback|backup|recovery|rto|rpo|migration plan)\b','What backup, rollback and recovery objectives are required?')}
AMB = {'fast':'Specify response or load time and workload.','quickly':'Specify response time and workload.','secure':'Specify access controls, encryption and threat assumptions.','easy to use':'Define usability criteria and target users.','user friendly':'Define measurable usability criteria.','accurate':'Define accuracy metric, target and test set.','scalable':'Define expected load and scaling target.','reliable':'Define uptime, failure handling and recovery targets.','robust':'Define expected failures and recovery behavior.','as soon as possible':'Specify a deadline.','etc':'List the remaining items or explicitly exclude them.'}

def split(text):
    return [re.sub(r'^\s*[-*•]\s*','',s.strip()) for s in re.split(r'(?<=[.!?])\s+|\n+|;\s*',text) if s.strip()]

def analyze(text):
    if not isinstance(text,str) or not text.strip() or len(text)>15000:
        raise ValueError('Enter 1–15,000 characters of requirement text.')
    rows=split(text)
    if not rows or len(rows)>200: raise ValueError('Provide 1–200 statements.')
    m=model(); probs=m.predict_proba(rows); classes=m.classes_
    req=[]; flags=[]
    for i,(s,p) in enumerate(zip(rows,probs),1):
        top=p.argmax(); score=float(p[top]); label=str(classes[top])
        # Confidence is an uncalibrated model score; low-score statements abstain.
        req.append({'id':f'R{i:02d}','statement':s,'type':label if score>=.45 else 'Needs review','suggested_type':label,'score':round(score,3)})
        for term,question in AMB.items():
            if re.search(r'\b'+re.escape(term)+r'\b',s,re.I):
                flags.append({'id':f'R{i:02d}','term':term,'suggestion':question})
    active=dict(CHECKS)
    if re.search(r'\b(ai|chatbot|llm|model|assistant)\b',text,re.I): active.update(AI_CHECKS)
    if re.search(r'\b(cloud|aws|azure|migration|legacy servers)\b',text,re.I): active.update(CLOUD_CHECKS)
    coverage=[]
    for name,(pat,question) in active.items():
        evidence=[r['id'] for r in req if re.search(pat,r['statement'],re.I)]
        coverage.append({'topic':name,'status':'Mentioned' if evidence else 'Not detected','evidence':evidence,'question':question})
    # Narrow contradiction check: opposing assertions about an identical normalized feature phrase.
    positives={}; negatives={}
    for r in req:
        s=r['statement'].lower().strip(' .!?')
        match=re.match(r'^(?:the system|the app|the application|the platform|the service)\s+(must|shall)\s+(not\s+)?(.+)$',s)
        if match:
            (negatives if match[2] else positives).setdefault(match[3],[]).append(r['id'])
    conflicts=[{'evidence':positives[k]+negatives[k],'issue':'Opposing statements: '+k} for k in sorted(positives.keys() & negatives.keys())]
    hits=sum(c['status']=='Mentioned' for c in coverage)
    return {'requirements':req,'ambiguities':flags,'coverage':coverage,'coverage_percent':round(100*hits/len(coverage)), 'conflicts':conflicts,'disclaimer':'Draft only. Keyword mentions do not establish completeness; scores are uncalibrated. Human approval required.'}

if __name__=='__main__':
    from pathlib import Path
    text=Path(sys.argv[1]).read_text(encoding='utf-8') if len(sys.argv)>1 else SAMPLES['AI support assistant']
    print(json.dumps(analyze(text),indent=2,ensure_ascii=False))
