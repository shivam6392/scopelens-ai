# ScopeLens AI | Cynbit assessment
Independent prototype — Shivam Dwivedi

## Recruiter quick start (no setup)
Open `ScopeLens_AI_Demo.html` in a modern desktop browser (Chrome, Edge, Firefox). It embeds the trained model and app code; no network or server is needed. The initial AI support example is automatically analyzed. Click **Try sample scope change** to add three statements, including an intentional contradiction. Inspect evidence, guidance, draft backlog and change candidates. Export JSON and CSV.

## Reproduce
Python 3.10+ and Node.js 18+ recommended.
```
pip install -r requirements.txt
python build.py
python evaluate.py
node test_browser.js
```
Optional UI check: `pip install playwright`; install Chromium, adjust `executable_path` in `test_ui.py` if necessary, then `python test_ui.py`. The original environment blocked file:// navigation by administrative policy, so the smoke test injects the HTML into Chromium. A normal browser allowing local HTML can open the file directly.

## Files
- `data.py`: synthetic training/test examples and demo briefs
- `engine.py`: Python training and original baseline checks
- `export_model.py`: serializes trained sklearn model; `build.py`: packages the standalone HTML
- `logic.js`: browser inference, playbook retrieval, gap checks, change matching and draft tasks
- `template.html`: UI source; `ScopeLens_AI_Demo.html`: generated standalone app
- `evaluation.json`: Python results; `test_browser.js`: parity and workflow assertions; `test_ui.py`: optional browser smoke test

## Results and limitations
23/24 forced-choice synthetic classification accuracy, macro F1 0.958; 23 accepted at heuristic 0.45 score threshold, one abstention. 7 Python assertions, 34 Node assertions and 6 Chromium UI smoke checks passed. These are small synthetic sanity checks, not real-client performance. Scores are uncalibrated; retrieval and change matching are lexical. Draft acceptance criteria are templates. No generative LLM or vector database is implemented; production extension is described in the technical report. No proprietary Cynbit data. No pricing, scope approval or external action is automated.

## 90-second demo sequence
1. Explain why ambiguous scope matters in custom AI/software delivery.
2. Open the demo. Show original brief and 30% topic mentions; point out missing budget, acceptance and AI evaluation. A topic mention is not proof of completeness.
3. Show source ID plus retrieved PB-01/PB-02 guidance and draft task.
4. Click sample change, show three additions and contradiction in revised scope.
5. Export backlog and dossier. Explain the offline model and measured synthetic accuracy, then propose the four-week pilot.
