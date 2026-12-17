# ScopeLens AI
**From client conversations to engineering intelligence.**

Independent AI/ML internship assessment for Cynbit — Shivam Dwivedi.

## Review the assessment
| Deliverable | Link |
|---|---|
| AI Opportunity Report | [Read PDF](docs/AI_Opportunity_Report.pdf) |
| Technical Approach Report | [Read PDF](docs/Technical_Approach_Report.pdf) |
| Interactive browser demo | [Open live demo after Pages is enabled](https://shivam6392.github.io/scopelens-ai/) |
| Python API prototype | [Source and instructions](api/README.md) |
| Reproducible browser inference | [Source and instructions](browser/README.md) |

![Demo preview](docs/demo-preview.png)

## Why ScopeLens?
Unclear client requirements can lead to avoidable rework and disputed scope. ScopeLens classifies requirements, highlights ambiguity and missing topics, retrieves demo engineering guidance, compares scope revisions and drafts reviewable tasks. Findings are traceable to source statements.

## Try it locally
Open `docs/index.html` in a modern browser. It embeds the trained model; no API key or server is needed. For the separate Python REST API version:

```bash
cd api
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8501. See the [demo script](api/DEMO_SCRIPT.md).

## Evaluation
23/24 synthetic test statements classified correctly (95.83%, macro F1 0.958). The test set is small and synthetic. Reproduce the API checks using `python evaluate.py`, `python test_pro.py`, and `python test_http.py` inside `api/`. To reproduce browser inference, run `node test_browser.js` inside `browser/` (Node 18+). The browser and API are separate implementations; their interfaces and rule sets may differ.

## Limitations and next steps
This is an independent prototype, not a Cynbit product. It uses no proprietary client data. Retrieval is lexical; risk rules and scores are not calibrated probabilities. Human review is required. Generative LLM/RAG and production deployment are proposed extensions, not implemented capabilities. The reports describe an illustrative business case and a pilot plan.
