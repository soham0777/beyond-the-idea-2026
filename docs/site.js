const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;

// Hero: the light drifts by itself until someone takes it.
const panel=$('.panel');
if(panel){
  let mine=false,seen=true;
  const put=(x,y)=>{panel.style.setProperty('--x',x+'%');panel.style.setProperty('--y',y+'%')};
  const move=e=>{mine=true;const b=panel.getBoundingClientRect();put((e.clientX-b.left)/b.width*100,(e.clientY-b.top)/b.height*100)};
  panel.addEventListener('pointermove',move);panel.addEventListener('pointerdown',move);
  panel.addEventListener('pointerleave',()=>{mine=false});
  new IntersectionObserver(([e])=>seen=e.isIntersecting).observe(panel);
  let t=0,last=0;
  const drift=now=>{const d=Math.min(now-last,50);last=now;if(!mine&&seen){t+=d/1000;put(50+32*Math.sin(t*.42),42+15*Math.sin(t*.63))}requestAnimationFrame(drift)};
  if(!still)requestAnimationFrame(drift);
  const b=$('#all');
  b.addEventListener('click',()=>{const on=panel.classList.toggle('all');b.setAttribute('aria-pressed',on);b.textContent=on?'Back to one light':'Light the whole panel'});
}

// 76 lights: regroup the same dots and let each one travel to its new place.
const lights=$('.lights');
if(lights){
  const G=JSON.parse($('#groups').textContent);
  const dots=$$('i',lights);
  $$('.who .chip').forEach(c=>c.addEventListener('click',()=>{
    $$('.who .chip').forEach(o=>o.setAttribute('aria-pressed',o===c));
    const from=dots.map(d=>d.getBoundingClientRect());let k=0;
    lights.replaceChildren(...Object.entries(G[c.textContent]).map(([name,n])=>{
      const g=document.createElement('div'),d=document.createElement('div'),p=document.createElement('p'),b=document.createElement('b');
      d.className='dots';d.append(...dots.slice(k,k+=n));b.textContent=n;p.append(b,name);g.append(d,p);return g}));
    if(!still)dots.forEach((d,i)=>{const a=d.getBoundingClientRect();d.animate([{transform:`translate(${from[i].x-a.x}px,${from[i].y-a.y}px)`},{transform:'none'}],{duration:750,delay:i*4,easing:'cubic-bezier(.2,.7,.2,1)',fill:'backwards'})});
  }));
}

// Lamp dimmer, certificate name
$('#dim')?.addEventListener('input',e=>e.target.closest('.lamp').style.setProperty('--on',e.target.value/100));
$('#name')?.addEventListener('input',e=>{$('.cert span').textContent=e.target.value||'Your Name Here'});

// Photo viewer: works on every link to a big photo; without JavaScript the link just opens the photo.
const shots=$$('a[data-cap]');
if(shots.length){
  const d=document.createElement('dialog');d.setAttribute('aria-label','Photo viewer');
  d.innerHTML='<figure><img alt=""><figcaption><p></p><div><button class="btn" aria-label="Previous photo">‹</button><button class="btn" aria-label="Next photo">›</button><button class="btn">Close</button></div></figcaption></figure>';
  document.body.append(d);let at=0;
  const list=()=>shots.filter(a=>!a.hidden);
  const show=i=>{const L=list();at=(i+L.length)%L.length;const a=L[at],im=$('img',d);im.src=a.href;im.alt=$('img',a).alt;$('p',d).textContent=a.dataset.cap};
  shots.forEach(a=>a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey)return;e.preventDefault();show(list().indexOf(a));d.showModal()}));
  const [prev,next,close]=$$('button',d);
  prev.onclick=()=>show(at-1);next.onclick=()=>show(at+1);close.onclick=()=>d.close();
  d.addEventListener('click',e=>{if(e.target.tagName==='FIGURE')d.close()});
  d.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')show(at-1);if(e.key==='ArrowRight')show(at+1)});
  $$('.parts .chip').forEach(c=>c.addEventListener('click',()=>{
    $$('.parts .chip').forEach(o=>o.setAttribute('aria-pressed',o===c));
    $$('.wall a').forEach(a=>a.hidden=c.dataset.part&&a.dataset.part!==c.dataset.part)}));
}

// Toolkit: copy a message, print desk sheets
$$('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
  const m=$('#'+b.dataset.copy);
  try{await navigator.clipboard.writeText(m.textContent);b.textContent='Copied'}
  catch{getSelection().selectAllChildren(m);b.textContent='Selected, press Ctrl+C'}
  setTimeout(()=>b.textContent='Copy',2500)}));
$('#print')?.addEventListener('click',()=>{
  const names=$('#names').value.split('\n').map(s=>s.trim()).filter(Boolean);if(!names.length)return;
  let box=$('#sheets');if(!box){box=document.createElement('div');box.id='sheets';document.body.append(box)}
  box.replaceChildren(...names.map(n=>{const x=document.createElement('div');x.textContent=n;return x}));
  document.body.classList.add('sheets');print();document.body.classList.remove('sheets')});
