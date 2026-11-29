'use strict';
const $ = id => document.getElementById(id);
const STORAGE = 'scout.conversations.v1';
let chats = [], activeId, busy = false, connection = null;
try { const saved = JSON.parse(localStorage.getItem(STORAGE)); if (Array.isArray(saved)) chats = saved.filter(c => c && typeof c.id === 'string' && Array.isArray(c.messages)); } catch {}
function save() { try { localStorage.setItem(STORAGE, JSON.stringify(chats)); } catch {} }
function current() { return chats.find(c => c.id === activeId); }
function newChat() {
  if (busy) return;
  const empty = chats.find(c => c.messages.length === 0);
  if (empty) activeId = empty.id;
  else { const c = {id: crypto.randomUUID(), title: 'New conversation', updated: Date.now(), messages: []}; chats.unshift(c); activeId = c.id; }
  document.querySelector('.window').classList.remove('show-sidebar');
  $('error-banner').hidden = true;
  save(); render(); $('message-input').focus();
}
function shortTime(value) { return new Date(value).toLocaleTimeString([], {hour:'numeric', minute:'2-digit'}); }
function renderList() {
  const list = $('chat-list'); list.replaceChildren();
  const needle = $('search').value.toLowerCase();
  for (const c of [...chats].sort((a,b) => b.updated-a.updated)) {
    if (needle && !(c.title + ' ' + c.messages.map(m=>m.content).join(' ')).toLowerCase().includes(needle)) continue;
    const button = document.createElement('button'); button.className = 'chat-item' + (c.id === activeId ? ' active' : '');
    button.setAttribute('aria-current', c.id === activeId ? 'true' : 'false');
    const avatar = document.createElement('span'); avatar.className = 'avatar'; avatar.textContent = '✳'; avatar.setAttribute('aria-hidden','true');
    const body = document.createElement('div'), meta = document.createElement('div'); meta.className = 'chat-meta';
    const title = document.createElement('span'); title.className = 'chat-title'; title.textContent = c.messages.length ? c.title : 'Scoutie';
    const time = document.createElement('time'); time.className = 'chat-time'; time.textContent = shortTime(c.updated);
    const preview = document.createElement('p'); preview.className = 'chat-preview'; preview.textContent = c.messages.at(-1)?.content.replace(/[`#*]/g, '') || 'What would you like to figure out?';
    meta.append(title,time); body.append(meta,preview); button.append(avatar,body);
    button.addEventListener('click',()=> {if(busy)return; activeId=c.id; $('error-banner').hidden=true; document.querySelector('.window').classList.remove('show-sidebar'); render();});
    list.append(button);
  }
  if (!list.children.length) {const p=document.createElement('p');p.className='empty-search';p.textContent='No conversations found';list.append(p);}
  $('chat-count').textContent = String(chats.length);
}
function inlineText(element, text) {
  // Model output is untrusted. Render a small Markdown subset with text nodes only.
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  for(const part of parts) {
    if(part.startsWith('**') && part.endsWith('**')) {const strong=document.createElement('strong');strong.textContent=part.slice(2,-2);element.append(strong);}
    else if(part.startsWith('`') && part.endsWith('`')) {const code=document.createElement('code');code.textContent=part.slice(1,-1);element.append(code);}
    else element.append(document.createTextNode(part));
  }
}
function renderContent(container, text) {
  const pieces = text.split(/```[^\n]*\n([\s\S]*?)(?:```|$)/g);
  pieces.forEach((piece,index) => {
    if(index%2) {const pre=document.createElement('pre'),code=document.createElement('code');code.textContent=piece.replace(/\n$/,'');pre.append(code);container.append(pre);}
    else {for(const para of piece.trim().split(/\n\s*\n/)) {if(!para)continue;const p=document.createElement('p');inlineText(p,para);container.append(p);}}
  });
}
function render() {
  renderList(); const c = current(); if(!c)return;
  $('welcome').hidden = c.messages.length > 0;
  const date = new Date(c.updated); $('date-divider').textContent = date.toDateString() === new Date().toDateString() ? 'Today · ' + shortTime(c.updated) : date.toLocaleDateString([], {month:'short',day:'numeric'}) + ' · ' + shortTime(c.updated);
  const log=$('messages');log.replaceChildren();
  for(const m of c.messages) {
    const row=document.createElement('div');row.className='message-row '+m.role;
    if(m.role==='assistant'){const a=document.createElement('span');a.className='avatar tiny-avatar';a.textContent='✳';a.setAttribute('aria-hidden','true');row.append(a);}
    const stack=document.createElement('div');stack.className='message-stack';const bubble=document.createElement('div');bubble.className='bubble';renderContent(bubble,m.content);
    const caption=document.createElement('div');caption.className='message-caption';const time=document.createElement('span');time.textContent=m.role==='user' ? (m.pending?'Sending…':m.failed?'Not sent': 'Sent · '+shortTime(m.time)) : 'Scoutie · '+shortTime(m.time);caption.append(time);
    if(m.role==='assistant'){const copy=document.createElement('button');copy.className='copy-message';copy.textContent='Copy';copy.setAttribute('aria-label','Copy response');copy.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(m.content);copy.textContent='Copied';setTimeout(()=>copy.textContent='Copy',1600);}catch{copy.textContent='Copy unavailable';}});caption.append(copy);}
    stack.append(bubble,caption);row.append(stack);log.append(row);
  }
  $('typing').hidden = !busy; updateSend(); requestAnimationFrame(()=>{$('scroll-area').scrollTop=$('scroll-area').scrollHeight;});
}
function updateSend(){const unfinished=current()?.messages.at(-1)?.role==='user';$('send').disabled=busy||!connection?.ready||!$('message-input').value.trim()||unfinished;$('message-input').disabled=busy||unfinished;$('retry').disabled=busy||!connection?.ready;$('retry').textContent=connection?.ready?'Try again':'Waiting for model';$('new-chat').disabled=busy;document.querySelectorAll('[data-prompt]').forEach(b=>b.disabled=busy||!connection?.ready);}
function resize(){const input=$('message-input');input.style.height='auto';input.style.height=Math.min(input.scrollHeight,130)+'px';updateSend();}
async function refreshStatus(){try{const res=await fetch('/api/status');connection=await res.json();$('connection-label').textContent=connection.ready?connection.mode:connection.message.includes('ended')?'Cloud session ended':'Cloud model starting';$('status-dot').classList.toggle('online',connection.ready);$('connection-label').title=connection.message;$('connection-note').hidden=connection.ready;$('connection-note').textContent=connection.message;if(connection.tuned_score!=null){$('model-score').textContent=Math.round(connection.base_score*100)+' → '+Math.round(connection.tuned_score*100);$('model-name').textContent='Fine-tuned Scoutie · '+connection.model;$('model-link').href=connection.dashboard;}}catch{connection={ready:false};$('connection-label').textContent='Connection unavailable';$('status-dot').classList.remove('online');$('connection-note').hidden=false;$('connection-note').textContent='Cannot reach the local app server. Start it again to continue.';}updateSend();}
async function send(retry=false){
  if(busy)return; const c=current(); if(!c)return;
  if(!retry){const content=$('message-input').value.trim();if(!content||c.messages.at(-1)?.role==='user')return;c.messages.push({role:'user',content,time:Date.now(),pending:true});if(c.messages.length===1)c.title=content.slice(0,44);$('message-input').value='';resize();}
  else if(c.messages.at(-1)?.role!=='user')return;
  busy=true;c.updated=Date.now();const user=c.messages.at(-1);user.pending=true;user.failed=false;$('error-banner').hidden=true;save();render();
  try{
    const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),175000);
    let res;try{res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:c.messages.map(({role,content})=>({role,content}))}),signal:controller.signal});}finally{clearTimeout(timer);}
    const result=await res.json();if(!res.ok)throw new Error(result.error||'Scoutie could not reply. Try again.');
    user.pending=false;c.messages.push({role:'assistant',content:result.content,time:Date.now(),model_id:result.model_id});c.updated=Date.now();
    if(result.finish_reason==='length'){$('error-text').textContent='Scoutie reached its reply limit. Ask it to continue if you need more.';$('error-banner').hidden=false;$('retry').hidden=true;}
  }catch(error){user.pending=false;user.failed=true;$('error-text').textContent=error.name==='AbortError'?'That reply took too long. Your message is saved—try again.':error.message;$('error-banner').hidden=false;$('retry').hidden=false;}
  finally{busy=false;save();render();refreshStatus();if(!user.failed)$('message-input').focus();}
}
$('composer').addEventListener('submit',event=>{event.preventDefault();send();});
$('message-input').addEventListener('input',resize);
$('message-input').addEventListener('keydown',event=>{if(event.key==='Enter'&&!event.shiftKey&&!event.isComposing){event.preventDefault();send();}});
$('new-chat').addEventListener('click',newChat);$('search').addEventListener('input',renderList);
$('show-chats').addEventListener('click',()=>document.querySelector('.window').classList.add('show-sidebar'));
$('info-toggle').addEventListener('click',()=>{const info=$('model-info');info.hidden=!info.hidden;$('info-toggle').setAttribute('aria-expanded',String(!info.hidden));});
$('retry').addEventListener('click',()=>send(true));$('dismiss-error').addEventListener('click',()=>{$('error-banner').hidden=true;});
document.querySelectorAll('[data-prompt]').forEach(button=>button.addEventListener('click',()=>{$('message-input').value=button.dataset.prompt;send();}));
if(chats.length){activeId=[...chats].sort((a,b)=>b.updated-a.updated)[0].id;for(const c of chats)for(const m of c.messages)if(m.pending){m.pending=false;m.failed=true;}render();if(current().messages.at(-1)?.role==='user'){$('error-text').textContent='This message is waiting for a reply.';$('error-banner').hidden=false;}}
else newChat();
refreshStatus();setInterval(refreshStatus,30000);
