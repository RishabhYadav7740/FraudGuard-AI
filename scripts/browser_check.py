from pathlib import Path
import json
import time
import httpx
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
state = json.loads((ROOT/'logs/services.json').read_text(encoding='utf-8-sig'))
base, api = state['frontend'], state['backend']
screens = ROOT/'reports/screenshots'
errors = []
routes = {'':'Overview','dashboard':'Analytics','predict':'Single prediction','batch':'Batch prediction',
          'transactions':'Transactions','alerts':'Fraud alerts','model':'Model performance','live':'Live monitoring'}

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome', headless=False, chromium_sandbox=True)
    page = browser.new_page(viewport={'width':1440,'height':1000}, accept_downloads=True)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda message: errors.append((message.text, message.location)) if message.type == 'error' else None)
    for attempt in range(10):
        try:
            page.goto(base)
            break
        except Exception:
            if attempt == 9:
                raise
            time.sleep(1)
    expect(page.get_by_role('heading',level=1)).to_be_visible()
    page.screenshot(path=screens/'overview.png',full_page=True)

    page.get_by_role('link',name='Single prediction').click()
    page.get_by_role('button',name='Sample high risk',exact=True).click()
    page.get_by_role('button',name='Analyse transaction').click()
    expect(page.get_by_role('heading',name='SHAP contributions')).to_be_visible(timeout=60000)
    page.screenshot(path=screens/'predict.png',full_page=True)

    page.get_by_role('link',name='Batch prediction').click()
    with page.expect_download() as download:
        page.get_by_role('link',name='Sample CSV').click()
    assert download.value.suggested_filename=='sample_transactions.csv'
    page.locator('input[type=file]').set_input_files(ROOT/'data/samples/sample_transactions.csv')
    page.get_by_role('button',name='Analyse batch').click()
    expect(page.get_by_role('button',name='Download results')).to_be_visible(timeout=120000)
    with page.expect_download() as download:
        page.get_by_role('button',name='Download results').click()
    assert download.value.suggested_filename=='fraudguard-predictions.csv'
    page.screenshot(path=screens/'batch.png',full_page=True)

    page.get_by_role('link',name='Transactions',exact=True).click()
    expect(page.get_by_role('button',name='Next')).to_be_enabled()
    page.get_by_role('button',name='Next').click()
    expect(page.get_by_text('26–',exact=False)).to_be_visible(timeout=5000)
    page.get_by_role('button',name='Previous').click()
    with page.expect_response(lambda response: 'type=TRANSFER' in response.url and response.ok):
        page.get_by_label('Type',exact=True).select_option('TRANSFER')
    expect(page.get_by_role('cell',name='TRANSFER',exact=True).first).to_be_visible()
    page.get_by_role('button',name='#',exact=False).first.click()
    expect(page.get_by_role('heading',name='Original inputs')).to_be_visible()
    page.screenshot(path=screens/'transactions.png',full_page=True)

    page.get_by_role('link',name='Fraud alerts').click()
    alert=page.get_by_label('Status for alert',exact=False).first
    expect(alert).to_be_visible()
    alert.select_option('under review')
    expect(alert).to_have_value('under review')
    page.screenshot(path=screens/'alerts.png',full_page=True)

    page.get_by_role('link',name='Model performance').click()
    expect(page.get_by_role('heading',name='Global SHAP importance')).to_be_visible()
    page.screenshot(path=screens/'model.png',full_page=True)

    page.get_by_role('link',name='Live monitoring').click()
    page.get_by_role('button',name='Start simulation').click()
    expect(page.get_by_role('cell',name='simulation',exact=True).first).to_be_visible(timeout=60000)
    page.get_by_role('button',name='Pause').click()
    expect(page.get_by_role('button',name='Resume simulation')).to_be_enabled()
    page.get_by_role('button',name='Resume simulation').click()
    page.get_by_role('button',name='Stop',exact=True).click()
    expect(page.get_by_role('status')).to_have_text('stopped')
    count=httpx.get(api+'/analytics').json()['total']
    time.sleep(3)
    assert count==httpx.get(api+'/analytics').json()['total']
    page.screenshot(path=screens/'live.png',full_page=True)

    page.get_by_role('link',name='Analytics',exact=True).click()
    expect(page.get_by_role('heading',name='Daily transaction trends')).to_be_visible()
    with page.expect_download() as download:
        page.get_by_role('button',name='Export CSV').click()
    assert download.value.suggested_filename=='fraudguard-transactions.csv'
    page.screenshot(path=screens/'dashboard.png',full_page=True)
    page.set_viewport_size({'width':390,'height':844})
    page.get_by_role('button',name='Toggle navigation').click()
    expect(page.get_by_role('link',name='Model performance')).to_be_visible()
    page.get_by_role('link',name='Analytics',exact=True).click()
    page.get_by_role('button',name='Use dark mode').click()
    expect(page.locator('html')).to_have_attribute('data-theme','dark')
    page.screenshot(path=screens/'dashboard-mobile.png',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth'), 'Mobile document overflows'
    assert not errors, errors
    browser.close()
print('Verified 8 pages, single and batch scoring, CSV downloads, transaction filters, alert updates, simulation stop, mobile navigation and browser console.')






