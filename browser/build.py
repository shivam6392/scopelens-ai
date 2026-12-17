from pathlib import Path
import export_model
p=Path(__file__).parent
(p/'ScopeLens_AI_Demo.html').write_text((p/'template.html').read_text().replace('__MODEL__',(p/'model.json').read_text()).replace('__LOGIC__',(p/'logic.js').read_text()),encoding='utf-8')
