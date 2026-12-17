from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1400,'height':1000}); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(Path(__file__).with_name('ScopeLens_AI_Demo.html').read_text());assert page.locator('#result').is_visible();assert page.locator('#evidence .card').count()==6;page.locator('#change').click();assert 'Added' in page.locator('#delta').inner_text();assert 'contradiction(s)' in page.locator('#delta').inner_text();
    with page.expect_download() as dl: page.locator('#export').click()
    assert dl.value.suggested_filename=='scopelens_dossier.json';
    with page.expect_download() as dl: page.locator('#csv').click()
    assert dl.value.suggested_filename=='scopelens_backlog.csv';page.screenshot(path='/mnt/data/ScopeLens_Demo_Preview.png');page.locator('#brief').fill('');page.locator('#run').click();assert page.locator('#error').inner_text();assert not errors,errors;b.close()
print('Browser UI: 6 smoke checks passed; no page errors.')
