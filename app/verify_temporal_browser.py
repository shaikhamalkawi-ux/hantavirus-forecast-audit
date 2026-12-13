"""Public, licensed-example-only browser regression; no protected inputs."""
import os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
def check_next_example(page):
 # Exact UI contract for the licensed example, not a substring or bypass.
 assert page.locator('#temporalRange').input_value()=='1'
 assert page.locator('#temporalDirection').input_value()=='later'
 metrics=page.locator('#temporalCards .metric strong').all_inner_texts()
 assert metrics[:2]==['3','3'], metrics
 moves=page.locator('#temporalMoves tr').all()
 actual=[row.locator('td').all_inner_texts() for row in moves]
 assert actual==[['Jun','Jul','3']], actual
 assert page.locator('#temporalWitness').is_visible()

def check_mutation_rejection(page):
 # Deliberately corrupt each field; the new check must reject all three.
 n=0
 for idx,bad in [(0,'May'),(1,'Aug'),(2,'2')]:
  cell=page.locator('#temporalMoves tr td').nth(idx);orig=cell.inner_text()
  cell.evaluate('(e,v)=>e.textContent=v',bad)
  try:
   check_next_example(page)
  except AssertionError:
   n+=1
  else:
   raise AssertionError('Witness mutation escaped verification')
  finally:
   cell.evaluate('(e,v)=>e.textContent=v',orig)
 check_next_example(page)
 return n

with sync_playwright() as p:
 args=dict(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 if os.environ.get('CHROMIUM_PATH'): args['executable_path']=os.environ['CHROMIUM_PATH']
 b=p.chromium.launch(**args)
 ctx=b.new_context(offline=True,accept_downloads=True)
 page=ctx.new_page(); errors=[]; requests=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:requests.append(r.url))
 # set_content tests the standalone HTML with no network, even in a file://-restricted environment.
 page.set_content((P/'forecast_comparison_audit.html').read_text())
 page.click('#example');page.select_option('#temporalRange','1');page.select_option('#temporalDirection','later')
 check_next_example(page);n=check_mutation_rejection(page)
 with page.expect_download() as d:page.click('#temporalExport')
 j=json.loads(Path(d.value.path()).read_text())['temporal']
 assert j['reverse']['r']==3 and j['reverse']['moves']==[{'from':6,'to':7,'count':3}]
 assert j['direction']=='later' and j['radius']==1
 assert n==3 and not errors and not requests,(n,errors,requests)
 b.close()
 print('PASS: exact June-to-July witness, 3/3 corrupted UI fields rejected, JSON export, offline and no JS errors.')
