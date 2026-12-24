// 開発元の小窓の確認: PW=<playwright の場所> node shot3.cjs
const {chromium}=require(process.env.PW);
(async()=>{
  const b=await chromium.launch(), base='http://127.0.0.1:8803/llm-compare/', out=__dirname+'/shots/', errs=[];
  const open=async(w,h,q='',o={})=>{const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:o.s||1,isMobile:!!o.m,hasTouch:!!o.m,locale:'ja-JP'});const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto(base+q);await p.waitForTimeout(300);return p};
  const st=p=>p.evaluate(()=>({labs:[...document.querySelectorAll('#pop input[name=v]')].map(x=>x.closest('label').innerText.replace(/\s+/g,' ')+(x.checked?'✓':'')).join(' | '),more:document.querySelector('#pop .more')?.innerText,h:[...document.querySelectorAll('#pop h2')].map(x=>x.innerText),ph:document.querySelector('#pop').clientHeight,sh:document.querySelector('#pop').scrollHeight,q:location.search,count:document.querySelector('#count').innerText.replace(/\n/g,' ')}));
  let p=await open(1440,900); await p.screenshot({path:out+'pc.png'});
  await p.click('[data-pop=who]'); console.log('既定',await st(p)); await p.screenshot({path:out+'pc-who.png'});
  await p.click('[data-act=more]'); const m=await st(p); console.log('全部',m.more,m.labs.split(' | ').length,m.h);
  await p.click('[data-act=more]');
  await p.click('#labq'); await p.keyboard.type('nvi',{delay:30}); console.log('さがす',await st(p),await p.evaluate(()=>[document.activeElement.id,document.activeElement.value]));
  await p.check('#pop input[value=nvidia]'); await p.screenshot({path:out+'pc-who-q.png'});
  await p.keyboard.press('Escape'); await p.click('[data-pop=who]'); console.log('選んだ社が残る',await st(p));
  await p.click('#labq'); await p.keyboard.type('zzz'); console.log('なし',await p.evaluate(()=>document.querySelector('#pop').innerText.replace(/\n/g,' ')));
  await p.keyboard.press('Escape'); await p.click('[data-pop=size]'); await p.screenshot({path:out+'pc-size.png'});
  p=await open(1440,900,'?detail=anthropic/claude-opus-5-6,anthropic/claude-sonnet-5-5'); await p.screenshot({path:out+'pc-open.png'});
  p=await open(390,844,'',{m:1,s:2}); await p.screenshot({path:out+'sp.png'}); await p.tap('[data-pop=who]'); await p.waitForTimeout(150); console.log('sp',(await st(p)).ph,(await st(p)).sh); await p.screenshot({path:out+'sp-who.png'});
  console.log('errors',errs); await b.close();
})();
