const port=19277;
let tab;
for(let i=0;i<55;i++){
 try {tab=(await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(x=>x.type==='page' && x.url.includes('english-hub'));if(tab)break;}catch{}
 await new Promise(r=>setTimeout(r,500));
}
if(!tab)throw Error('Packaged app never opened its learning page');
const ws=new WebSocket(tab.webSocketDebuggerUrl);
await new Promise((ok,bad)=>{ws.onopen=ok;ws.onerror=bad;});
const expression=`(async()=>{ for(let i=0;i<40&&!document.querySelector('#view-onboard.on');i++)await new Promise(r=>setTimeout(r,250)); if(!document.querySelector('#view-onboard.on'))return 'NO_ONBOARDING'; document.querySelector('#onboard-name').value='Release QA';document.querySelector('#onboard-level').value='0';document.querySelector('#onboard-form').requestSubmit();if(!document.querySelector('#view-home.on'))return 'NO_HOME';showView('starter');starterLesson(0,0);if(!document.querySelector('#starter-body').textContent.includes('Say your name'))return 'NO_LESSON';const src=GLOW_AUDIO[GLOW_BASICS[0].model]; const response=await fetch(src);if(!response.ok || (await response.arrayBuffer()).byteLength<1000)return 'NO_BUNDLED_AUDIO';return 'PASS';})()`;
const result=await new Promise((ok,bad)=>{const timer=setTimeout(()=>bad(Error('Desktop UI smoke timed out')),20000);ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id!==1)return;clearTimeout(timer);ok(m.result?.result?.value||m.result?.exceptionDetails||m.error);};ws.send(JSON.stringify({id:1,method:'Runtime.evaluate',params:{expression,awaitPromise:true,returnByValue:true}}));});
ws.close(); if(result!=='PASS')throw Error(JSON.stringify(result));console.log('PASS: installed app launches, first-run profile works, beginner lesson and its local audio exist.');
