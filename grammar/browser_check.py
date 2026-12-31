"""Optional local browser test. Requires Playwright and a Chromium installation."""
import sys
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

url = Path(sys.argv[1]).resolve().as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which('chromium'))
    for width in [1440,390]:
        page = browser.new_page(viewport={'width':width,'height':900},offline=True)
        page.set_default_timeout(5000)
        errors = []
        page.on('pageerror',lambda exc: errors.append(str(exc)))
        page.goto(url)
        page.locator('#sense').wait_for(timeout=5000)
        assert page.locator('h2').inner_text()=='to'
        page.locator('#sense').select_option('to_g3')
        page.get_by_text('to_g3',exact=True).first.wait_for()
        assert page.locator('#detail .mono').inner_text()=='to_g3'
        page.locator('#find').fill('by')
        first = page.locator('#list a').first
        assert first.locator('strong').inner_text()=='by'
        first.click()
        page.wait_for_function("document.querySelector('h2').textContent === 'by'")
        page.locator('#find').fill('')
        page.locator('#hint summary').click()
        assert page.locator('#wordset a').count()>0
        page.locator('#hint summary').click()
        for mode in ['given','separate','all_readings','matched']:
            page.locator('#mode').select_option(mode)
            page.wait_for_function("(m)=>location.hash==='#'+m+'/by_g1' && document.querySelector('#detail .mono').textContent === 'by_g1'",arg=mode)
            page.locator('#kind').select_option('starts')
            n = int(page.locator('#numbers b').first.inner_text().split('–')[-1])
            assert page.locator('#list .item').count()==n
            page.locator('#kind').select_option('built')
            first=page.locator('#list a').first
            dest=first.get_attribute('href')
            first.click()
            page.wait_for_url('**'+dest)
            page.wait_for_function("document.querySelector('#detail .mono').textContent === location.hash.split('/')[1]")
            assert page.locator('#detail .chip').count()
            page.locator('#prev').click()
            page.wait_for_function("document.querySelector('#step').textContent.startsWith('Step '+document.querySelector('#numbers b').textContent.split('–').pop()+' of ')")
            page.locator('#next').click()
            page.wait_for_url('**'+dest)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
            page.locator('#kind').select_option('all')
            page.goto(url+'#'+mode+'/by_g1')
            page.get_by_text('by_g1',exact=True).first.wait_for(timeout=4000)
        page.goto(url+'#matched/to_g3')
        page.get_by_text('to_g3',exact=True).first.wait_for(timeout=4000)
        assert not errors,errors
        print(width, 'passed')
        page.close()
    browser.close()
