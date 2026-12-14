/* A phone never needs a native editor. On desktop physical keys still work. */
(() => {
  const selector = 'textarea,input:not([type]),input[type=text],input[type=search],input[type=email],input[type=url],input[type=tel],input[type=password]';
  const touch = matchMedia('(hover:none) and (pointer:coarse)').matches || /Android|iPhone|iPad/.test(navigator.userAgent);
  let field, upper = false, symbols = false, panel;
  function eligible(el){return !!el.closest('#view-lesson,#view-practice,.tpanel,#view-section .exercise') || (location.pathname.endsWith('classic.html') && !/^#\/(?:settings|profile|welcome|learn|progress)(?:\/|$)/.test(location.hash));}
  function prep(el) {
    if(!eligible(el))return;
    for (const [k,v] of Object.entries({inputmode:touch?'none':(el.getAttribute('inputmode')||'text'),autocomplete:'off',autocorrect:'off',autocapitalize:'none',spellcheck:'false'})) el.setAttribute(k,v);
    if (touch && !el.readOnly) { el.dataset.glowKeyboard = ''; el.readOnly = true; }
  }
  function scan(root) { if (root.matches?.(selector)) prep(root); root.querySelectorAll?.(selector).forEach(prep); }
  function hide() { field = null; if (panel) panel.hidden = true; document.body.classList.remove('gk-open'); }
  function update(action) {
    if (!field?.isConnected) return hide();
    if (action === 'Done') { const el = field; hide(); el.blur(); if (el.tagName === 'INPUT') { el.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true})); if(el.isConnected && el.form) el.form.requestSubmit(); } return; }
    if (action === 'Hide') return hide();
    if (action === 'Shift' || action === '123' || action === 'ABC') { upper = action === 'Shift' ? !upper : false; symbols = action !== 'Shift' ? !symbols : symbols; const focused = panel.contains(document.activeElement); draw(); if (focused) panel.querySelector('[data-key="'+(symbols?'ABC':action==='ABC'?'123':'Shift')+'"]').focus(); return; }
    let a = field.selectionStart ?? field.value.length, b = field.selectionEnd ?? a;
    let ch = action === 'Space' ? ' ' : action === 'Enter' ? '\n' : action === 'Backspace' ? '' : action;
    if (action === 'Backspace' && a === b && a > 0) a -= Array.from(field.value.slice(0,a)).pop().length;
    if (field.maxLength >= 0 && field.value.length - (b-a) + ch.length > field.maxLength) return;
    if (field.selectionStart !== null) field.setRangeText(ch,a,b,'end'); else field.value = field.value.slice(0,a)+ch+field.value.slice(b);
    field.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:action==='Backspace'?'deleteContentBackward':'insertText',data:ch}));
    if (upper) { upper=false; const focused = panel.contains(document.activeElement); draw(); if (focused) panel.querySelector('[data-key="Shift"]').focus(); }
  }
  function draw() {
    const rows = symbols ? [[...'1234567890'],[..."@#%&-+()/'"],[...'!?.,:;_']] : ['qwertyuiop','asdfghjkl','zxcvbnm'].map(r=>[...(upper?r.toUpperCase():r)]);
    rows[2].unshift(symbols?'ABC':'Shift'); rows[2].push('Backspace');
    rows.push([...(symbols?[]:['123']),',','Space',"'",'.',...(field.tagName==='TEXTAREA'?['Enter']:[]),'Done']);
    panel.replaceChildren();
    const title = document.createElement('div'); title.className='gk-title'; title.textContent='GLOW KEYS · NO AUTOCORRECT';
    const close = document.createElement('button'); close.type='button'; close.dataset.key='Hide'; close.textContent='Hide'; title.append(close); panel.append(title);
    for(const row of rows) { const line=document.createElement('div'); line.className='gk-row'; for(const label of row) {const key=document.createElement('button');key.type='button';key.dataset.key=label;key.textContent=label==='Backspace'?'⌫':label==='Shift'?'⇧':label==='Enter'?'↵':label;key.ariaLabel=label;if(label==='Shift')key.setAttribute('aria-pressed',String(upper));line.append(key);}panel.append(line); }
    document.body.style.setProperty('--gk-height',panel.offsetHeight+'px');
  }
  function open(el) {
    if (!el || !eligible(el) || el.disabled || (el.readOnly && !('glowKeyboard' in el.dataset))) return;
    if (!panel) { panel=document.createElement('section');panel.className='glow-keys';panel.ariaLabel='Glow on-screen keyboard';document.body.append(panel);panel.addEventListener('pointerdown',e=>{if(e.target.closest('button'))e.preventDefault();});panel.addEventListener('click',e=>{const k=e.target.closest('[data-key]');if(k)update(k.dataset.key);}); }
    if (el===field && !panel.hidden) return;
    field=el;upper=false;symbols=false;panel.hidden=false;document.body.classList.add('gk-open');draw();
    requestAnimationFrame(()=>{if(field===el && field.getBoundingClientRect().bottom>panel.getBoundingClientRect().top-8) field.scrollIntoView({block:'center',behavior:'instant'});});
  }
  let pointerField=null;
  document.addEventListener('focusin',e=>{if(e.target.matches(selector)){prep(e.target);if(touch&&pointerField!==e.target)open(e.target);}});
  document.addEventListener('pointerdown',e=>{pointerField=e.target.closest(selector);if(pointerField)prep(pointerField);else if(!e.target.closest('.glow-keys'))hide();},true);
  document.addEventListener('click',e=>{const t=e.target.closest(selector);if(touch&&t)open(t);pointerField=null;});
  document.addEventListener('pointercancel',()=>{pointerField=null;});
  document.addEventListener('keydown',e=>{ if(e.key==='Escape' && field){e.stopImmediatePropagation();hide();}else if(e.altKey && e.key.toLowerCase()==='k' && document.activeElement.matches(selector)){e.preventDefault();open(document.activeElement);}},true);
  document.addEventListener('paste',e=>{ if(e.target.matches(selector) && eligible(e.target))e.preventDefault(); });
  window.addEventListener('hashchange',hide);
  new MutationObserver(records=>{for(const r of records)for(const n of r.addedNodes)if(n.nodeType===1&&!n.closest('.glow-keys'))scan(n);if(field&&!field.isConnected)hide();}).observe(document.body,{subtree:true,childList:true});
  scan(document);
  window.glowHideKeys = hide;
})();
