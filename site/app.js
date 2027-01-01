const $=id=>document.getElementById(id);
const en=document.documentElement.lang==='en';
const locale=en?{
 all:'All',read:'Read',readMark:'✓ Read',unread:'Read article ↗',minutes:n=>n+' min',count:(shown,total,done)=>shown+' of '+total+' questions · Read '+done+'/'+total,
 error:'Could not load questions. Refresh to try again.'
}:{
 all:'全部',read:'已读',readMark:'✓ 已读',unread:'读一点 ↗',minutes:n=>'约 '+n+' 分钟',count:(shown,total,done)=>'显示 '+shown+' / '+total+' 个问题 · 已读 '+done+'/'+total,
 error:'问题加载失败，请刷新重试。'
};
let data,category='all',read=new Set();
function loadRead(){try{read=new Set(JSON.parse(localStorage.getItem('modernlife-read')||'[]'));}catch{read=new Set();}}
loadRead();
const node=(tag,text,className)=>{const e=document.createElement(tag);if(text!==null&&text!==undefined)e.textContent=text;if(className)e.className=className;return e;};
const getWorld=id=>data.worlds.find(w=>w.id===id);
function card(item,featured=false){
 const a=node('a',null,featured?'feature':'card'); a.href=item.url;
 const w=getWorld(item.world);
 const info=node('span',null,'meta');info.append(node('small',item.id+' / '+w.icon+' '+(w.label||w.name)),node('small',locale.minutes(item.minutes)));
 a.append(info,node('h3',item.title),node('p',item.summary));
 a.append(node('span',read.has(item.id)?locale.readMark:locale.unread,'bottom'));
 return a;
}
function listing(){
 if(!data)return;
 const q=$('search').value.trim().toLocaleLowerCase();
 const items=data.items.filter(x=>{
   const w=getWorld(x.world);
   return (category==='all'||x.world===category)&&[x.id,x.title,x.summary,w.name,w.label,w.description].join(' ').toLocaleLowerCase().includes(q);
 });
 $('articles').replaceChildren(...items.map(item=>card(item)));$('empty').hidden=items.length!==0;
 $('count').textContent=locale.count(items.length,data.items.length,data.items.filter(x=>read.has(x.id)).length);
}
function filters(){
 $('filters').replaceChildren(...[{id:'all',label:locale.all,icon:''},...data.worlds].map(w=>{
  const b=node('button',(w.icon?w.icon+' ':'')+(w.label||w.name));
  b.type='button';b.dataset.world=w.id;b.setAttribute('aria-pressed',String(category===w.id));
  b.onclick=()=>{category=w.id;for(const btn of $('filters').querySelectorAll('button'))btn.setAttribute('aria-pressed',String(btn.dataset.world===category));listing();};
  return b;
 }));
}
function worldLinks(){
 $('worldlinks').replaceChildren(...data.explore.map(x=>{
  const a=node('a',null,'worldlink');a.href=x.url;a.target='_blank';a.rel='noopener noreferrer';
  const content=node('span');content.append(node('h3',x.title+' · '+x.name),node('p',x.note));
  a.append(node('span',x.icon),content,node('span','↗'));return a;
 }));
}
function featured(){$('featured').replaceChildren(...['013','011','022'].map(id=>data.items.find(x=>x.id===id)).filter(Boolean).map(x=>card(x,true)));}
function route(){
 if(!data)return; const hash=location.hash.slice(1);
 if(hash==='random'){
  let previous;try{previous=sessionStorage.getItem('modernlife-last');}catch{}
  const candidates=data.items.filter(x=>x.id!==previous);const pool=candidates.length?candidates:data.items;const item=pool[Math.floor(Math.random()*pool.length)];
  if(item){try{sessionStorage.setItem('modernlife-last',item.id);}catch{}location.replace(item.url);return;}
 }
 if(hash&&/^\d{3}$/.test(hash)){const target=data.items.find(x=>x.id===hash);if(target)location.replace(target.url);}
}
fetch('data.json').then(r=>{if(!r.ok)throw Error();return r.json();}).then(d=>{data=d;featured();filters();listing();worldLinks();route();}).catch(()=>{$('empty').hidden=false;$('empty').textContent=locale.error;});
$('search')?.addEventListener('input',listing);
function refreshRead(){loadRead();if(data){featured();listing();}}
window.addEventListener('pageshow',refreshRead);
window.addEventListener('storage',e=>{if(e.key==='modernlife-read')refreshRead();});
window.addEventListener('hashchange',route);
document.querySelector('[data-language-switch]')?.addEventListener('click',e=>{
 const hash=location.hash;if(['#learn','#topics','#explore','#home'].includes(hash)){e.currentTarget.href=e.currentTarget.href.split('#')[0]+hash;}
});
let statChecks=0;
const statsTimer=setInterval(()=>{const total=$('busuanzi_site_pv'),today=$('busuanzi_today_pv');statChecks+=1;if(total&&today&&/\d/.test(total.textContent)&&/\d/.test(today.textContent)){$('visitor-stats')?.classList.add('ready');clearInterval(statsTimer);}else if(statChecks>=20){clearInterval(statsTimer);}},500);
