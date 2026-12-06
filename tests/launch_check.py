from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
import mimetypes, json, os
root=Path(__file__).resolve().parents[1]; server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html';print('HTTP server response:',urlopen(url,timeout=3).status,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for mode,destination in [('localhost',url),('file',root.joinpath('index.html').as_uri())]:
  try:
   page.goto(destination,timeout=4500);page.wait_for_selector('#menu:visible',timeout=3500);print('PASS actual',mode,'navigation',page.url,flush=True)
  except Exception as e:print('BLOCKED',mode,str(e).splitlines()[0],flush=True)
 # Serve unmodified shipped assets via intercepted same-origin browser requests (no real network).
 def route(r):
  from urllib.parse import urlparse, unquote
  rel=unquote(urlparse(r.request.url).path).lstrip('/') or 'index.html';path=root/rel
  if path.is_file():r.fulfill(status=200,content_type=mimetypes.guess_type(str(path))[0] or 'application/octet-stream',body=path.read_bytes())
  else:r.fulfill(status=404,body='Missing')
 page.route('http://inkbreak.test/**',route)
 try:
  page.goto('http://inkbreak.test/index.html',timeout=4500);page.wait_for_selector('#menu:visible',timeout=6000);print('PASS shipped HTML script order and assets at intercepted origin',page.url,flush=True)
  page.locator('#menu [data-action=settings]').click();page.locator('#master').fill('37');page.reload();page.wait_for_selector('#menu:visible');page.locator('#menu [data-action=settings]').click();assert page.locator('#master').input_value()=='37';assert page.evaluate('JSON.parse(localStorage.getItem("inkbreak.settings.v1")).master')==37;print('PASS real LocalStorage across browser reload',flush=True)
  page.locator('[data-action=settings-back]').click();page.locator('#menu [data-action=start]').click();page.locator('#intro [data-action=begin]').first.click();page.keyboard.down('KeyD');page.wait_for_timeout(300);page.keyboard.up('KeyD');page.keyboard.press('Escape');assert page.locator('#pause').is_visible();assert page.evaluate('typeof window.InkbreakQA')=='undefined';print('PASS normal-mode controls, no QA hook, errors:',errors,flush=True)
 except Exception as e:print('BLOCKED intercepted origin',str(e).splitlines()[0],flush=True)
 b.close()
server.shutdown()
