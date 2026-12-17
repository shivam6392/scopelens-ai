# ScopeLens AI — Product-grade internship prototype
Independent demonstration for Cynbit, not a Cynbit product. No client data or external model services are used.

## Quick start (Python 3.10+)
```bash
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8501. Choose a sample and analyze. Review the P0/P1/P2 queue, evidence IDs, retrieved demo playbooks, acceptance-test templates and JSON export. Scroll to Change intelligence and compare the preloaded versions. The app binds to localhost only.

## Architecture
- `engine.py`: trained word/character TF-IDF + logistic regression, score-based abstention, ambiguity and coverage checks, narrow exact contradiction detection.
- `intelligence.py`: priority rules, retrieval from 11 authored demo playbook snippets via TF-IDF cosine similarity, review-only acceptance templates, exact + character n-gram scope comparison.
- `app.py`: HTTP API `POST /analyze` with `{ "text": "..." }`, `POST /compare` with `{ "before": "...", "after": "..." }`; `index.html` is the browser UI.
- `data.py`: 64 synthetic training and 24 separate synthetic evaluation examples.
- `evaluate.py`, `test_pro.py`, `test_http.py`: repeatable checks. Run `python evaluate.py` and `python test_pro.py`.

## Limits
The 95.83% classification accuracy and 0.958 macro F1 are synthetic sanity checks, not evidence of production accuracy. Risk priorities are rules, not calibrated project failure probabilities. Retrieval is lexical, not a generative RAG system. Playbooks are fictional demo guidance, not Cynbit policies. Revision candidates are lexical and can miss paraphrases or pair unrelated items; review required. Missing topic means no matching keyword, not proven absence. The acceptance templates do not automatically derive complete tests. No real client data, production security, deployment or live LLM integration. Proposed LLM architecture is described in the technical report.
