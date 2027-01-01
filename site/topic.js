(() => {
 const reader=document.getElementById('reader');
 const chapters=[...reader.querySelectorAll('.editorial-chapter')];
 const links=[...reader.querySelectorAll('.editorial-sidebar nav a')];
 const bar=document.querySelector('.reading-meter');
 const percent=document.getElementById('topic-percent');
 const en=document.documentElement.lang==='en';
 const toc=document.getElementById('topic-toc');
 const compact=matchMedia('(max-width:700px)');
 if(compact.matches)toc.open=false;
 compact.addEventListener('change',e=>{toc.open=!e.matches;});
 links.forEach(a=>a.addEventListener('click',()=>{if(compact.matches)toc.open=false;}));
 let scheduled=false;
 function paint(){
   scheduled=false;
   const r=reader.getBoundingClientRect();
   const n=Math.max(0,Math.min(100,Math.round(-r.top/Math.max(1,r.height-innerHeight)*100)));
   bar.setAttribute('aria-valuenow',String(n));
   bar.querySelector('i').style.width=n+'%';
   percent.textContent=n+'%';
   let active=-1;
   chapters.forEach((el,i)=>{if(el.getBoundingClientRect().top<Math.min(220,innerHeight*.35))active=i;});
   links.forEach((a,i)=>{if(i===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
 }
 function queue(){if(!scheduled){scheduled=true;requestAnimationFrame(paint);}}
 addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue);addEventListener('load',queue);queue();
 const theme=document.getElementById('topic-theme');
 let selected='system';
 try{selected=localStorage.getItem('modernlife-topic-theme')||'system';}catch{}
 if(!['system','light','dark'].includes(selected))selected='system';
 function renderTheme(){
   if(selected==='system')delete document.body.dataset.theme;else document.body.dataset.theme=selected;
   theme.textContent=en?({system:'◐ System',light:'☀ Light',dark:'☾ Dark'})[selected]:({system:'◐ 系统',light:'☀ 浅色',dark:'☾ 深色'})[selected];
 }
 theme.hidden=false;renderTheme();
 theme.addEventListener('click',()=>{selected=({system:'light',light:'dark',dark:'system'})[selected];try{localStorage.setItem('modernlife-topic-theme',selected);}catch{}renderTheme();});
 document.querySelector('.editorial-header .lang-switch')?.addEventListener('click',e=>{const hash=location.hash;if(/^#(?:chapter-|photo-|ref-)\d+$/.test(hash))e.currentTarget.href=e.currentTarget.href.split('#')[0]+hash;});
})();
