import os,http.server,threading
from playwright.sync_api import sync_playwright
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','www'))
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/opt/google/chrome/chrome'),args=['--no-sandbox']);page=b.new_page(**p.devices['Pixel 7']);page.set_default_timeout(4000);page.goto(f'http://127.0.0.1:{s.server_port}');page.locator('#onboard-name').fill('Alex');page.locator('#onboard-level').select_option('0');page.get_by_role('button',name='Continue').click();page.get_by_role('button',name='▶ Start',exact=True).click();page.get_by_role('button',name='Start lesson').click();page.get_by_role('button',name='Listen',exact=False).click();page.wait_for_function('glowPlayer && glowPlayer.currentTime > .1');page.get_by_role('button',name='Continue').click();zone=page.locator('#starter-words');zone.get_by_role('button',name='Sam.').click();assert 'Not yet' in page.locator('#starter-note').inner_text();page.screenshot(path=os.environ.get('GLOW_SCREENSHOT','/tmp/Glow-English-Beginner.png')); 
 for word in ('My','name','is','Sam.'):zone.get_by_role('button',name=word,exact=True).click()
 zone.get_by_role('button',name='Continue').click();page.get_by_role('button',name='live',exact=True).click();assert 'Try another answer' in page.locator('#starter-note').inner_text();page.get_by_role('button',name='name',exact=True).click();page.get_by_role('button',name='Finish lesson').click();assert 'Next: Ask for help' in page.locator('#starter-body').inner_text();assert page.evaluate('JSON.parse(localStorage.brightEnglishHub2).done["starter:0"]')==1
 print('Fresh Pre-Entry user: audio, word-order correction, quiz retry, XP/progress, next lesson OK')
