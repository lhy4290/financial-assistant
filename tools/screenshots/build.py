import json, pathlib
"""產生手機截圖用的頁面：build/app.html（注入操作腳本的 index.html）與每個畫面的手機外框 build/f-<id>.html"""
here = pathlib.Path(__file__).parent
repo = here.parent.parent
out = here / 'build'
out.mkdir(exist_ok=True)
src = open(repo / 'index.html', encoding='utf-8').read()

# id, caption, setup config
SHOTS = [
 ('onb',     '01 首次使用說明',          {'onb': False}),
 ('home',    '02 輸入每月金額',          {}),
 ('card',    '03 展開方案細節',          {}),
 ('table',   '04 表格模式並排比較',      {'view': 'table'}),
 ('gloss',   '05 欄位白話解釋',          {}),
 ('ladder',  '06 門檻階梯',              {}),
 ('stale',   '07 資料過期標示',          {'stale': True}),
 ('risk',    '08 風險提醒說明',          {}),
 ('explain', '09 AI 白話解釋',           {}),
 ('buy',     '10 問「該買哪個」',        {}),
 ('freeex',  '11 拆解一句話（免費範例）', {}),
 ('preview', '12 拆解一句話（付費預覽）', {}),
 ('fraud',   '13 詐騙話術辨識',          {}),
 ('teaser',  '14 付費版預告',            {}),
 ('quota',   '15 今日次數用完',          {'quota': 5}),
 ('pro',     '16 付費版完整拆解',        {'plan': 'pro'}),
 ('plans',   '17 免費版與付費版',        {}),
 ('ent',     '18 企業方案驗證',          {}),
 ('disclose','19 中立原則與揭露',        {}),
]
json.dump([[a, b] for a, b, _ in SHOTS], open(out / 'shots.json', 'w', encoding='utf-8'), ensure_ascii=False)

pre = """<script>
const CFG = %s;
const ID = location.hash.slice(1); const C = CFG[ID] || {};
localStorage.clear();
if (C.onb !== false) localStorage.setItem('fa.onboarded', 'true');
localStorage.setItem('fa.plan', JSON.stringify(C.plan || 'free'));
localStorage.setItem('fa.amount', '2000');
if (C.view) localStorage.setItem('fa.view', JSON.stringify(C.view));
if (C.stale) localStorage.setItem('fa.staleDemo', 'true');
if (C.quota) localStorage.setItem('fa.quota.' + new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Taipei' }), String(C.quota));
Element.prototype.scrollIntoView = function () {};
</script>""" % json.dumps({a: c for a, _, c in SHOTS})

post = """<script>
(async () => {
  const w = ms => new Promise(r => setTimeout(r, ms));
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const to = (el, off = 10) => window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - off);
  const lastMsg = () => $$('#chat .msg.ai').pop();
  const say = async (mode, q) => { $('[data-tab=ai]').click(); setAiMode(mode); await w(50); ask(q); await w(900); };
  switch (ID) {
    case 'card':   $('.plan .tog').click(); to($('#plans').closest('section')); break;
    case 'table':  to($('#plans').closest('section')); break;
    case 'gloss':  $('.plan .tog').click(); to($('#plans').closest('section')); $('.plan-body .q[data-field="成本"]').click(); break;
    case 'ladder': $$('.ladder .tog')[1].click(); to($('#ladder').closest('section'), 12); break;
    case 'stale':  to($('#plans').closest('section')); break;
    case 'risk':   $('#view-compare .risk [data-tog]').click(); to($('#view-compare .risk'), 300); break;
    case 'explain':await say('explain', 'ETF 跟基金差在哪？'); to(lastMsg(), 70); break;
    case 'buy':    await say('explain', '直接告訴我該買哪個'); to(lastMsg(), 70); break;
    case 'freeex': await say('decompose', '不要買股票，買黃金和比特幣'); $$('#chat .evid .tog')[0].click(); to(lastMsg(), 70); break;
    case 'preview':await say('decompose', '存 ETF 就對了，放著不用管'); to(lastMsg(), 70); break;
    case 'fraud':  await say('explain', '老師說加入群組保證月賺 10%'); to(lastMsg(), 70); break;
    case 'teaser': $('[data-tab=ai]').click(); setAiMode('decompose'); await w(50); $('.teaser .tog').click(); break;
    case 'quota':  $('[data-tab=ai]').click(); await w(50); $('.paywall [data-tog]').click(); to($('#paywall'), 330); break;
    case 'pro':    await say('decompose', '不要買股票，買黃金和比特幣'); $$('#chat .evid .tog')[0].click(); to(lastMsg(), 70); break;
    case 'plans':  $('[data-tab=me]').click(); to($('#plansCompare'), 60); break;
    case 'ent': {  $('[data-tab=me]').click(); const t = $$('#view-me .tog').find(b => b.textContent.includes('員工福利'));
                   t.click(); $('#entCode').value = 'DEMO2026'; $('#entBtn').click(); to(t.closest('section'), 200); break; }
    case 'disclose': $('[data-tab=me]').click(); $$('#disclosure .tog').slice(0, 2).forEach(b => b.click()); to($('#disclosure'), 20); break;
  }
})();
</script>"""
open(out / 'app.html', 'w', encoding='utf-8').write(src.replace('<head>', '<head>' + pre, 1).replace('</body>', post + '</body>'))

frame = """<!doctype html><html><head><meta charset="utf-8"><style>
body{margin:0;width:520px;height:960px;background:#e9ecf1;display:flex;flex-direction:column;align-items:center;
  font-family:-apple-system,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}
.cap{margin:22px 0 14px;font-size:20px;font-weight:700;color:#1d2430}
.phone{box-sizing:border-box;width:402px;height:856px;border-radius:52px;background:#14161a;padding:6px;box-shadow:0 18px 40px rgba(0,0,0,.22),inset 0 0 0 1.5px #3a3d44}
.screen{position:relative;width:390px;height:844px;border-radius:46px;overflow:hidden;background:#f5f6f8}
.status{height:47px;display:flex;justify-content:space-between;align-items:center;padding:4px 30px 0 34px;font-size:15px;font-weight:600;color:#1d2430}
.island{position:absolute;top:11px;left:50%;transform:translateX(-50%);width:122px;height:35px;border-radius:20px;background:#000}
.icons{display:flex;gap:6px;align-items:center}
.bat{width:24px;height:12px;border:1.5px solid #1d2430;border-radius:4px;padding:1px}.bat i{display:block;height:100%;width:78%;background:#1d2430;border-radius:2px}
iframe{display:block;width:390px;height:797px;border:0}
.home{position:absolute;bottom:8px;left:50%;transform:translateX(-50%);width:134px;height:5px;border-radius:3px;background:#111;opacity:.85;pointer-events:none}
</style></head><body><div class="cap">@@CAP@@</div><div class="phone"><div class="screen">
<div class="status"><span>9:41</span><span class="icons">
<svg width="18" height="12" viewBox="0 0 18 12"><rect x="0" y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" y="0" width="3" height="12" rx="1"/></svg>
<svg width="16" height="12" viewBox="0 0 16 12" fill="none" stroke="#1d2430" stroke-width="1.8" stroke-linecap="round"><path d="M1 4.2a10 10 0 0 1 14 0M3.6 6.9a6.3 6.3 0 0 1 8.8 0"/><circle cx="8" cy="10" r="1.3" fill="#1d2430" stroke="none"/></svg>
<span class="bat"><i></i></span></span></div>
<div class="island"></div>
<iframe src="app.html#@@ID@@"></iframe><div class="home"></div></div></div></body></html>"""
for sid, cap, _ in SHOTS:
    open(out / f'f-{sid}.html', 'w', encoding='utf-8').write(frame.replace('@@CAP@@', cap).replace('@@ID@@', sid))
print(len(SHOTS), 'frames built')
