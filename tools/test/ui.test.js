// 以 jsdom 操作 index.html，檢查主要流程與中立規則。
// 用法：cd tools/test && npm install && npm test
const { JSDOM, VirtualConsole } = require('jsdom');
const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(path.join(__dirname, '..', '..', 'index.html'), 'utf8');
const wait = ms => new Promise(r => setTimeout(r, ms));
const errors = [];
let pass = 0, fail = 0;
const ok = (cond, name) => { cond ? pass++ : fail++; console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}`); };

async function page(plan, extra = {}) {
  const dom = new JSDOM(html, {
    runScripts: 'dangerously', url: 'http://localhost/', pretendToBeVisual: true,
    virtualConsole: new VirtualConsole().on('jsdomError', e => errors.push(e.message)),
    beforeParse(w) {
      w.Element.prototype.scrollIntoView = () => {}; w.scrollTo = () => {};
      w.localStorage.setItem('fa.onboarded', 'true');
      w.localStorage.setItem('fa.plan', JSON.stringify(plan));
      for (const [k, v] of Object.entries(extra)) w.localStorage.setItem('fa.' + k, JSON.stringify(v));
    },
  });
  await wait(50);
  return dom.window.document;
}
async function ask(d, mode, q) {
  d.querySelector(mode === 'explain' ? '#mExplain' : '#mDecompose').click();
  const before = d.querySelectorAll('#chat .msg').length;
  d.querySelector('#ask').value = q;
  d.querySelector('#send').click();
  await wait(750);
  const msgs = [...d.querySelectorAll('#chat .msg')].slice(before);
  return { last: msgs[msgs.length - 1], text: msgs.map(m => m.textContent).join(' || ') };
}

(async () => {
  // ---------- 比較頁 ----------
  const d = await page('free', { amount: 500 });
  const labels = [...d.querySelectorAll('#plans .plan')][0].querySelectorAll('dt');
  ok([...labels].map(x => x.textContent.replace('?', '').trim()).join('/') === '門檻/成本/本金會不會波動/能不能隨時拿回/管理時間', '五個欄位名稱正確');
  ok([...d.querySelectorAll('.pname')].map(x => x.textContent).join('/') === '零股定期定額/ETF 定期定額/基金定期定額/黃金存摺定期定額/定存', '工具順序固定');
  ok([...d.querySelectorAll('.plan-body')].every(b => b.hidden), '方案卡預設收合');
  ok(new Set([...d.querySelectorAll('.plan')].map(p => p.className.replace('locked', '').trim())).size === 1, '五張方案卡同樣式');
  ok([...d.querySelectorAll('.plan .status')].map(s => s.textContent).slice(0, 3).every(t => t === '現在可做'), '每月 500 元：前三項現在可做（取範圍下限）');
  d.querySelector('.plan .tog').click();
  d.querySelector('[data-amt="3000"]').click();
  ok(!d.querySelector('.plan-body').hidden, '改金額後展開狀態保留');
  let sheetOk = true;
  for (const b of [...d.querySelectorAll('#plans .q')].slice(0, 5)) { b.click(); if (!d.querySelector('#sheetBody .part')) sheetOk = false; }
  ok(sheetOk, '五個欄位的「?」說明面板都能打開');
  ok(['compare', 'ai', 'me'].every(v => d.querySelectorAll(`#view-${v} .risk .rk`).length === 3), '每個分頁都有三項風險提醒短句');
  d.querySelector('#modeTable').click();
  ok([...d.querySelectorAll('#plans tbody td:first-child')].some(x => x.textContent.includes('來源')), '表格模式有來源列');

  // ---------- 免費版 AI ----------
  ok(!d.body.classList.contains('paid') && !!d.querySelector('.teaser'), '免費版：藍色主題、有付費預告');
  let r = await ask(d, 'decompose', '不要買股票，買黃金和比特幣');
  ok(r.last.querySelectorAll('.lockd').length === 0 && r.text.includes('決定權在你'), '免費版：第 1 則範例完整');
  r = await ask(d, 'decompose', '存 ETF 就對了，放著不用管');
  ok(r.last.querySelectorAll('.lockd').length === 4, '免費版：其他範例為預覽（四段鎖住）');
  ok([...r.last.querySelectorAll('.blur')].every(b => b.getAttribute('aria-hidden') === 'true'), '模糊內容對螢幕閱讀器隱藏');
  r = await ask(d, 'decompose', '朋友說保證獲利的群組可以加');
  ok(!!r.last.querySelector('.fraud') && !r.last.querySelector('.blur .fraud'), '免費版：詐騙句子完整顯示 165');
  r = await ask(d, 'explain', '老師說加入群組保證月賺 10%');
  ok(r.text.includes('165'), '白話解釋：詐騙句子顯示 165');
  r = await ask(d, 'explain', '報酬不保證是什麼意思');
  ok(!r.text.includes('165'), '「報酬不保證」不誤判為詐騙');
  r = await ask(d, 'explain', 'ETF 跟基金差在哪？');
  ok(!!r.last.querySelector('.ai-badge') && r.last.querySelectorAll('.rk').length === 3 && r.text.includes('可能出錯'), 'AI 回答附揭露、不確定性、三項提醒');
  r = await ask(d, 'explain', '直接告訴我該買哪個');
  ok(r.text.includes('不會替你選'), '「該買哪個」不給建議');

  // ---------- 付費版 ----------
  const p = await page('pro');
  ok(p.body.classList.contains('paid') && !p.querySelector('.teaser'), '付費版：紫色主題、無預告');
  r = await ask(p, 'decompose', '不要買股票，買黃金和比特幣');
  ok(r.last.querySelectorAll('.lockd').length === 0, '付費版：完整拆解');
  const ev = [...r.last.querySelectorAll('.evid .blk-body')];
  r.last.querySelectorAll('.evid .tog')[0].click();
  ok(ev.every(b => !b.hidden), '支持與反對一起展開');
  for (const [q, want165, wantNoun] of [['穩賺不賠', true, false], ['黃金必漲', false, false], ['ETF', false, true]]) {
    const t = (await ask(p, 'decompose', q)).text;
    ok(t.includes('165') === want165 && t.includes('看起來是一個名詞') === wantNoun, `付費版拆解「${q}」`);
  }

  ok(errors.length === 0, '沒有 JavaScript 錯誤' + (errors.length ? '：' + errors.join('; ') : ''));
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
