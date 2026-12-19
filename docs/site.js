const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;

// 76 dots: regroup them and let each one travel to its new place.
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

// One-sentence exercise: empty boxes show an idea from the stage
const pitch=$('#pitch');
if(pitch){
  const EX=JSON.parse($('#examples').textContent),F=$$('input',pitch);let n=0;
  const say=()=>{
    const bold=F.map(i=>{const b=document.createElement('b');b.textContent=i.value.trim()||i.placeholder;return b});
    $('#line').replaceChildren('We help ',bold[0],' to ',bold[1],' with ',bold[2],'.');
    const words=$('#line').textContent.split(/\s+/).length,mine=F.some(i=>i.value.trim());
    $('#count').textContent=!mine?`This is the idea of ${EX[n][0]}${/[.!?]$/.test(EX[n][0])?'':','} in our words.`:F.some(i=>!i.value.trim())?'Fill in all three boxes.':`${words} words. `+(words<=25?'Say it out loud, then ask someone to repeat it.':'Too long to repeat. Cut it to 25 words or fewer.')};
  F.forEach(i=>i.addEventListener('input',say));
  $('#other').addEventListener('click',()=>{n=(n+1)%EX.length;F.forEach((i,k)=>{i.value='';i.placeholder=EX[n][k+1]});say()});
}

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
}

// Filter chips: teams by area, replies by team, photos by part of the event
$$('[data-filter]').forEach(box=>box.addEventListener('click',e=>{
  const c=e.target.closest('.chip');if(!c)return;
  const [key,want]=Object.entries(c.dataset)[0];
  $$('.chip',box).forEach(o=>o.setAttribute('aria-pressed',o===c));
  $$(`.${box.dataset.filter}>*`).forEach(x=>x.hidden=!!want&&x.dataset[key]!==want)}));

// Phones start with eight replies; without JavaScript all of them show.
const notes=$('.notes');
if(notes){notes.classList.add('short');['.more','[data-filter=notes]'].forEach(q=>$(q).addEventListener('click',()=>notes.classList.remove('short')))}

// Chart tips: the same words are in the table under each chart.
if($('[data-tip]')){
  const tip=document.createElement('div');tip.id='tip';document.body.append(tip);
  const show=e=>{const t=e.target.closest?.('[data-tip]');tip.classList.toggle('on',!!t);if(!t)return;
    tip.textContent=t.dataset.tip;const b=tip.getBoundingClientRect();
    tip.style.left=Math.max(8,Math.min(e.clientX+14,innerWidth-b.width-8))+'px';tip.style.top=(e.clientY>b.height+24?e.clientY-b.height-12:e.clientY+20)+'px'};
  addEventListener('pointermove',show,{passive:true});addEventListener('pointerdown',show,{passive:true});addEventListener('scroll',()=>tip.classList.remove('on'),{passive:true});
}

// Small-screen menu closes after a choice
$$('.bar details a').forEach(a=>a.addEventListener('click',()=>a.closest('details').open=false));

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
