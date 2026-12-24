// 横スクロール・アイコン・「?」・説明ページの確認: PW=<playwright の場所> node shot5.cjs
const {chromium}=require(process.env.PW);
(async()=>{
  const b=await chromium.launch(), base='http://127.0.0.1:8803/llm-compare/', out=__dirname+'/shots/', errs=[];
  const open=async(w,h,q='',m,loc='ja-JP')=>{const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:m?2:1,isMobile:!!m,hasTouch:!!m,locale:loc});const p=await c.newPage();p.on('pageerror',e=>errs.push(q+' '+e.message));await p.goto(base+q);await p.waitForTimeout(250);return p};
  const st=p=>p.evaluate(()=>{const s=document.querySelector('#scroll');return JSON.stringify({cols:document.querySelector('[data-pop=cols] b').textContent,check:document.querySelector('#sx').checked,canScroll:getComputedStyle(s).overflowX=='auto'&&s.scrollWidth>s.clientWidth,squeeze:s.classList.contains('squeeze'),table:s.querySelector('table').offsetWidth,box:s.clientWidth,q:location.search})});
  const tip=p=>p.evaluate(()=>{const t=document.querySelector('#tip');return t.hidden?'(閉)':t.innerText.replace(/\n+/g,' / ')+(t.querySelector('a')?' → '+t.querySelector('a').getAttribute('href'):'')});
  let p;
  for(const w of [360,390,430]){p=await open(w,844,'',1); console.log('sp',w,await st(p),await p.evaluate(()=>[...document.querySelectorAll('tr.c th')].map(x=>Math.round(x.offsetWidth)).join(',')))}
  p=await open(1440,900); console.log('最初',await st(p));
  // 列を1つずつ足して、いつ自動で入るか
  await p.click('[data-pop=cols]'); const ks=await p.evaluate(()=>[...document.querySelectorAll('#pop input[name=cols]:not(:checked)')].map(x=>x.value));
  for(const k of ks){await p.check(`#pop input[value=${k}]`); const s=JSON.parse(await st(p)); console.log(' +'+k,s.cols,s.table,s.check?'横スクロール入':'')}
  await p.keyboard.press('Escape'); await p.screenshot({path:out+'x-auto.png'});
  await p.uncheck('#sx'); console.log('手で切る',await st(p)); await p.screenshot({path:out+'x-squeeze.png'});
  await p.reload(); await p.waitForTimeout(200); console.log('開き直し',await st(p));
  await p.click('[data-pop=cols]'); await p.click('[data-act=def]'); console.log('最初の列',await st(p)); await p.keyboard.press('Escape');
  await p.check('#sx'); console.log('4列で手で入れる',await st(p));
  // 説明
  p=await open(1440,900); await p.hover('[data-q=score]'); await p.waitForTimeout(100); console.log('? に乗せる',await tip(p)); await p.screenshot({path:out+'tip-score.png'});
  await p.hover('#tip a'); await p.waitForTimeout(300); console.log('吹き出しへ移っても残る',(await tip(p)).slice(0,12));
  await p.mouse.move(1200,700); await p.waitForTimeout(300); console.log('離す',await tip(p));
  await p.hover('tbody tr:nth-child(9) [data-i]'); await p.waitForTimeout(100); console.log('アイコン',await tip(p)); await p.screenshot({path:out+'tip-icon.png'});
  const before=await p.evaluate(()=>location.search); await p.click('[data-q=size]'); console.log('? を押しても並びは変わらない',before==await p.evaluate(()=>location.search)); await p.mouse.move(1200,700); await p.waitForTimeout(300); console.log('押すと残る',(await tip(p)).slice(0,14)); await p.keyboard.press('Escape'); console.log('Esc',await tip(p));
  await p.focus('[data-s=eci]'); await p.keyboard.press('Tab'); console.log('Tab',(await tip(p)).slice(0,14)); await p.keyboard.press('Enter'); console.log('Enter でリンクへ',await p.evaluate(()=>document.activeElement.textContent)); await p.keyboard.press('Escape'); console.log('Esc で戻る',await p.evaluate(()=>document.activeElement.dataset.q));
  // 説明ページへ行って、絞り込みを残して戻る
  p=await open(1440,900,'?v=openai&cols=open,eci,ar_all,ar_code,ar_ja,pin,pout'); await p.hover('[data-q=lmarena]'); await p.waitForTimeout(100); await p.screenshot({path:out+'tip-group.png'}); await p.click('#tip a'); await p.waitForTimeout(250);
  console.log('説明ページ',decodeURIComponent(p.url().split('/').pop()),await p.evaluate(()=>Math.round(document.querySelector(location.hash).getBoundingClientRect().top))); await p.screenshot({path:out+'guide.png'});
  await p.click('#other'); await p.waitForTimeout(200); console.log('英語へ',decodeURIComponent(p.url().split('/').pop())); await p.click('#back'); await p.waitForTimeout(250); console.log('表に戻る',await p.evaluate(()=>[location.search,document.querySelector('#count').innerText.replace(/\n/g,' ')]));
  p=await open(390,844,'',1); await p.screenshot({path:out+'x-sp.png'}); await p.tap('[data-q=score]'); await p.waitForTimeout(100); console.log('sp tap',(await tip(p)).slice(0,20)); await p.screenshot({path:out+'tip-sp.png'}); await p.tap('h1'); console.log('sp 外',await tip(p)); await p.tap('tbody tr:nth-child(3) [data-i]'); console.log('sp icon',await tip(p));
  p=await open(390,844,'?cols=open,eci,ar_all,ar_ja,size,date',1); console.log('sp 6列',await st(p));
  // 用語とリンク先がすべてそろっているか
  p=await open(1440,900,'?cols=open,eci,ar_all,ar_code,ar_ja,gpqa,fmath,simpleqa,aime,pin,pout,size,date,ctx,lic,link,lab');
  const ids=await p.evaluate(()=>[...document.querySelectorAll('[data-q]')].map(x=>[x.dataset.q,!!TERMS[x.dataset.q]]));
  await p.goto(base+'guide.html'); const miss=await p.evaluate(ids=>ids.filter(([i,ok])=>!ok||!document.getElementById(i)),ids); const dead=await p.evaluate(()=>[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash));
  console.log('? の数',ids.length,'欠け',miss,'切れたリンク',dead);
  await p.setViewportSize({width:390,height:844}); await p.screenshot({path:out+'guide-sp.png'}); console.log('guide sp はみ出し',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));
  console.log('errors',errs); await b.close();
})();
