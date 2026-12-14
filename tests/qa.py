from playwright.sync_api import sync_playwright
import http.server,threading,os,re,json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'www'))
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start(); url=f'http://127.0.0.1:{srv.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE', '/opt/google/chrome/chrome'),args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);
 context=b.new_context(**p.devices['Pixel 7']);page=context.new_page(); page.set_default_timeout(6000);errs=[];page.on('pageerror',lambda e: errs.append(str(e)))
 page.add_init_script("if(!localStorage.getItem('brightEnglishHub2'))localStorage.setItem('brightEnglishHub2', JSON.stringify({name:'Alex',xp:672,level:3,today:new Date().toDateString(),todayXP:13,lastDay:new Date().toDateString(),streak:3,done:{'grammar:0':1}})); if(!localStorage.getItem('elh.v1')) localStorage.setItem('elh.v1',JSON.stringify({name:'Classic learner',xp:155,level:'E2',layoutPicked:true}));");
 page.goto(url);page.locator('#view-home.on').wait_for(); assert page.locator('#goal-percent').text_content()=='72%';page.screenshot(path='/tmp/Glow-English-Phone.png');print('existing Glow records: OK');
 page.get_by_role('button',name='Settings').click();page.get_by_role('button',name='Lilac light').click();assert page.locator('html').get_attribute('data-glow')=='paper';page.locator('.dock [data-nav=home]').click();page.screenshot(path='/tmp/Glow-English-Light.png',animations='disabled');page.reload();assert page.locator('html').get_attribute('data-glow')=='paper';print('light theme and reload persistence: OK');
 page.get_by_role('button',name='Speaking Practice real conversations').click();page.locator('#chat-input').tap(); k=page.locator('.glow-keys'); assert page.locator('#chat-input').get_attribute('readonly') is not None; assert page.locator('#chat-input').get_attribute('inputmode')=='none';
 def type_reply(txt):
  page.locator('#chat-input').tap()
  for c in txt: k.locator('[data-key="'+('Space' if c==' ' else c)+'"]').tap()
  k.get_by_role('button',name='Done',exact=True).tap()
 type_reply('tea'); print(page.locator('#chat-log').inner_text(), page.locator('#chat-input').input_value()); assert 'take away' in page.locator('#chat-log').inner_text();type_reply('here');assert 'pay' in page.locator('#chat-log').inner_text();type_reply('card');print(page.locator('#role-status').text_content(),page.locator('#chat-log').inner_text());assert 'Conversation complete' in page.locator('#role-status').text_content();assert page.evaluate('JSON.parse(localStorage.getItem("brightEnglishHub2")).xp')==682;print('custom keyboard and three-turn roleplay: OK');
 page.locator('#tutor .xbtn').click();page.get_by_role('button',name='Quizzes Test what you know').click();
 for i in range(5):
  page.locator('#daily-quiz [data-answer]').first.click();page.locator('.mix-feedback button').click()
 assert re.search(r'\d / 5 correct',page.locator('#daily-quiz h2').inner_text()); print('new mixed quiz: OK')
 page.locator('.dock [data-nav=home]').click();page.get_by_role('button',name='Lessons Learn grammar & vocabulary').click();page.locator('#learn-sections').get_by_role('button',name=re.compile('Grammar')).click();page.get_by_role('button',name=re.compile('Polite requests and permission')).click();page.get_by_role('button',name='Could you repeat the platform number, please?').click();assert 'Correct' in page.locator('.feedback').inner_text();print('new lesson, quiz and completion: OK')
 page.evaluate("showView('practice')");page.get_by_role('button',name='Revise now').click();page.get_by_role('button',name='Reveal meaning').click();page.get_by_role('button',name='I knew it').click();assert 'Card 2 of 5' in page.locator('#flash-zone').inner_text();print('spaced review: OK')
 page.evaluate("showView('practice')");page.locator('.g-record-panel summary').click();page.locator('#self-record').click();page.wait_for_function("document.querySelector('#self-record').textContent==='Stop recording'");page.wait_for_timeout(850);page.locator('#self-record').click();page.locator('#self-audio').wait_for();assert page.locator('#self-audio').get_attribute('src').startswith('blob:');print('record and playback UI with virtual audio input: OK')
 page.locator('.dock [data-nav=achievements]').click();assert page.get_by_role('heading',name='Achievements').is_visible();assert 'On a roll' in page.locator('#g-achievements').inner_text();
 page.locator('.dock [data-nav=me]').click();page.locator('#view-me details summary').click();page.get_by_role('link',name='Original library').click();page.get_by_role('heading',name='Classic learner',exact=True).wait_for();assert page.evaluate('JSON.parse(localStorage.getItem("elh.v1")).xp')==155;print('original library retains independent progress: OK');
 context.set_offline(True);page.goto(url);page.locator('#view-home.on').wait_for();assert page.locator('html').get_attribute('data-glow')=='paper';page.goto(url+'/download.html');assert page.get_by_role('heading',name='Get Glow English').is_visible();print('service worker cache and offline navigation: OK');context.set_offline(False)
 d=b.new_page(viewport={'width':1320,'height':980});d.on('pageerror',lambda e:errs.append(str(e)));d.goto(url+'/download.html');d.get_by_role('heading',name='Get Glow English').wait_for();assert d.get_by_text('Awaiting release',exact=True).count()==4;d.screenshot(path='/tmp/Glow-English-Downloads.png',full_page=True);d.get_by_role('link',name='Open the web app').click();d.locator('#view-onboard.on').wait_for();d.screenshot(path='/tmp/Glow-English-Desktop.png');print('download cards do not mislabel old binaries: OK');
 assert not errs,errs
