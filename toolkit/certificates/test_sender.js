// Runs the real sender against a pretend sheet and a pretend Gmail. Nothing is sent.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/send_certificates.gs','utf8'), tpl=fs.readFileSync(__dirname+'/certificate_email.html','utf8');
// 76 made-up people: sheet row, name in the sheet, full name from the feedback form (empty = no feedback)
const csv=Array.from({length:76},(_,i)=>[String(i+2),i%7?`Student${i} Example`:`student${i}`,i%3?'':`Student${i} Full Example`]);
const list=csv.filter(([r,,f])=>f||!['18','78'].includes(r)).map(([r,n,f])=>({row:+r,sheetName:n,name:f||n,first:(f||n).split(' ')[0],file:r+'.pdf',feedback:!!f}));
const N=list.length, F=list.filter(p=>p.feedback).length; assert(N>70&&N<76&&F>0&&F<N);
function world({quota=100,yes=true,failAt,copies=1,code=src}={}){
  const head=Array(12).fill('x'); head[1]='1. Full Name'; head[2]='2. Personal Email ID'; head[11]='11. Team Name';
  const w={sent:[],alerts:[],rows:[head,...csv.map(([r,n])=>{const a=Array(12).fill('');a[1]=' '+n+'  ';a[2]=`s${r}@test.invalid`;a[11]='R&D <Team>';return a})]};
  const blob=(name,text='')=>({getName:()=>name,getDataAsString:()=>text,copyBlob(){return this},setContentType(){return this},setName(n){return {...this,label:n,file:name}}});
  const files=[blob('students.json',JSON.stringify(list)),blob('email.html',tpl),blob('email-header.jpg'),...list.map(p=>blob(p.file))];
  const ui={createMenu:()=>0,ButtonSet:{YES_NO:1},Button:{YES:'Y'},alert:(...a)=>{w.alerts.push(a[0]);return yes?'Y':'N'}};
  let k=0;
  const c={DriveApp:{getFilesByName:()=>{let i=0;return{hasNext:()=>i<copies,next:()=>(i++,{getBlob:()=>blob('zip')})}}},Utilities:{unzip:()=>files},
    SpreadsheetApp:{flush(){},getUi:()=>ui,getActive:()=>({getSheetByName:()=>({getDataRange:()=>({getValues:()=>w.rows.map(r=>[...r])}),getRange:(r,q)=>({setValue:v=>{w.rows[r-1][q-1]=v}})})})},
    LockService:{getDocumentLock:()=>({tryLock:()=>true})},MailApp:{getRemainingDailyQuota:()=>quota,sendEmail:(to,subject,body,o)=>{if(++k===failAt)throw Error('bad address');w.sent.push({to,subject,body,o})}},Session:{getActiveUser:()=>({getEmail:()=>'me@test.invalid'})}};
  vm.createContext(c); vm.runInContext(code,c); return Object.assign(w,{c});
}
let w=world(); w.c.sendAll(); assert.equal(w.sent.length,N); assert.equal(new Set(w.sent.map(s=>s.to)).size,N);
w.sent.forEach(s=>{const r=s.to.match(/\d+/)[0],n=list.find(x=>x.row==r).name; assert.equal(s.o.attachments[0].file,r+'.pdf'); assert(s.o.htmlBody.includes(n)&&s.subject.startsWith(n.split(' ')[0]+',')); assert(!/{{|undefined/.test(s.o.htmlBody+s.subject+s.body)); assert(s.o.htmlBody.includes('R&amp;D &lt;Team&gt;'))});
w.c.sendAll(); assert.equal(w.sent.length,N,'second run must not repeat anyone');
w=world({failAt:5}); w.c.sendAll(); assert.equal(w.sent.length,N-1); w.c.sendAll(); assert.equal(w.sent.length,N); assert.equal(new Set(w.sent.map(s=>s.to)).size,N);
w=world(); w.c.sendTest(); assert.deepEqual(w.sent.map(s=>s.to),['me@test.invalid']);
w=world({yes:false}); w.c.sendAll(); assert.equal(w.sent.length,0);
w=world({quota:N-1}); w.c.sendAll(); assert.equal(w.sent.length,0);
w=world(); [w.rows[3],w.rows[4]]=[w.rows[4],w.rows[3]]; assert.throws(()=>w.c.sendAll(),/no longer matches/); assert.equal(w.sent.length,0);
w=world({copies:2}); assert.throws(()=>w.c.sendAll(),/two files/); w=world({copies:0}); assert.throws(()=>w.c.sendAll(),/not in this/);
w=world({code:src.replace('ONLY_WITH_FEEDBACK = false','ONLY_WITH_FEEDBACK = true')}); w.c.sendAll(); assert.equal(w.sent.length,F); // the feedback-only switch
console.log('all sender checks passed');
