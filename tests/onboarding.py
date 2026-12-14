from playwright.sync_api import sync_playwright
import http.server,threading,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'www'));
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start();u=f'http://127.0.0.1:{s.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE', '/opt/google/chrome/chrome'),args=['--no-sandbox']);errs=[]
 for width in (320,390,1280):
  c=b.new_context(viewport={'width':width,'height':844},has_touch=width<700,is_mobile=width<700,device_scale_factor=1);page=c.new_page();page.set_default_timeout(5500);page.on('pageerror',lambda e:errs.append(str(e)));page.goto(u);assert page.locator('#view-onboard.on').is_visible();assert not page.locator('.dock').is_visible();n=page.locator('#onboard-name');n.click();assert n.get_attribute('readonly') is None;assert page.locator('.glow-keys:visible').count()==0;n.fill('Alex');page.locator('#onboard-level').select_option('2');
  if width==390:page.screenshot(path='/tmp/Glow-English-Start.png')
  page.get_by_role('button',name='Continue').click();assert page.locator('#view-home.on').is_visible();assert 'Entry 2' in page.locator('#chip-level').text_content();page.reload();assert page.locator('#view-home.on').is_visible();page.get_by_role('button',name='Settings').click();n=page.locator('#me-name');n.click();assert n.get_attribute('readonly') is None;assert page.locator('.glow-keys:visible').count()==0;n.fill('Alex learner');page.locator('#me-level').select_option('3');page.get_by_role('button',name='Save profile').click();assert page.get_by_text('Download options').count()==0;
  if width==390:page.screenshot(path='/tmp/Glow-English-Settings.png')
  assert page.evaluate('window.glowBack()');assert 'Alex learner' in page.locator('#greeting').text_content();assert 'Entry 3' in page.locator('#chip-level').text_content();page.get_by_role('button',name='Lessons Learn grammar & vocabulary').click();page.locator('#global-search').focus();assert page.locator('.glow-keys:visible').count()==0;assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.goto(u+'/download.html');assert page.get_by_role('heading',name='Get Glow English').is_visible();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');c.close();print(width,'first-start, defaults, startup egress, settings native keyboard, saved data, separately addressed download page OK')
 page=b.new_page();page.goto(u);page.locator('#onboard-name').fill('Placement tester');page.locator('#onboard-level').select_option('test');page.get_by_role('button',name='Continue').click();page.get_by_role('button',name='Start the test').click();
 for i in range(10):page.locator('#placement-zone .opt').first.click()
 assert page.get_by_role('heading',name='Your level:',exact=False).is_visible();page.get_by_role('button',name='Go to My Path').click();assert page.locator('#view-path.on').is_visible();assert not errs,errs;print('complete 10-question placement path OK')
