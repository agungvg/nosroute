import re
p="web/index.html"; s=open(p).read()
# logo swap: data URI img -> assets
s=re.sub(r'<img src="data:image/png;base64,[^"]+" alt="NosRoute logo">','<img src="assets/logo.webp" alt="NosRoute logo">',s)
s=s.replace('<meta property="og:description"','<meta property="og:image" content="assets/cover.png">\n<link rel="icon" href="assets/logo.webp">\n<meta property="og:description"')
# hero image + chart inside diagram, before svg
hero='''<figure class="heroart"><img src="assets/hero.webp" alt="Routing core sending light trails to three GPU cards, best fit highlighted"><figcaption><span class="livechip">● BEST FIT</span> RTX 3090 · $0.144/hr <span>vs 4090 $0.400 · A100 $0.675</span></figcaption></figure>
<div class="chart" aria-label="Price comparison chart">
<div class="crow win"><span>3090</span><i style="--w:21%"></i><b>$0.144</b></div>
<div class="crow"><span>4090</span><i style="--w:59%"></i><b>$0.400</b></div>
<div class="crow"><span>A100</span><i style="--w:100%"></i><b>$0.675</b></div>
<p>Est. USD/hr, bundled snapshot 2026-12-25 · 16 GB / 60 min worked example</p></div>
'''
if 'heroart' not in s:
    s=s.replace('<svg viewBox="0 0 420 210"',hero+'<svg viewBox="0 0 420 210"')
css='''
/* premium v2 */
body{background:radial-gradient(900px 500px at 85% -5%,rgba(233,166,58,.13),transparent 60%),radial-gradient(700px 420px at -10% 30%,rgba(53,201,184,.07),transparent 60%),var(--bg)}
.wrap{max-width:1180px;padding:0 20px 72px}
nav{position:sticky;top:0;z-index:20;background:rgba(10,13,18,.86);backdrop-filter:blur(14px);padding:14px 2px}
nav img{width:42px;height:42px;border-radius:12px;border-color:rgba(233,166,58,.45);box-shadow:0 6px 24px rgba(233,166,58,.25)}
nav .brand{font-size:21px}
.hero{padding:56px 0 18px;gap:36px}
h1{font-size:clamp(44px,8vw,76px);letter-spacing:-.045em}
h1 em{background:linear-gradient(92deg,#f6c56b,#e9a63a 55%,#c9822a);-webkit-background-clip:text;background-clip:text;color:transparent}
.lede{font-size:19px;line-height:1.65}
.btn{border-radius:12px;padding:15px 26px;box-shadow:0 10px 30px rgba(233,166,58,.28);transition:.25s}
.btn:hover{transform:translateY(-2px)}
.diagram{padding:14px;border-radius:22px;background:linear-gradient(180deg,#151b28,#0e1219);box-shadow:0 30px 80px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.06)}
.heroart{margin:0 0 14px;border-radius:16px;overflow:hidden;position:relative;border:1px solid var(--line2)}
.heroart img{width:100%;display:block;aspect-ratio:16/9;object-fit:cover;animation:heroIn 1.1s ease both}
@keyframes heroIn{from{opacity:0;transform:scale(1.04)}to{opacity:1;transform:none}}
.heroart figcaption{position:absolute;left:12px;bottom:12px;background:rgba(5,8,13,.82);backdrop-filter:blur(8px);border:1px solid rgba(53,201,184,.4);border-radius:10px;padding:8px 12px;font-family:var(--mono);font-size:12.5px}
.heroart figcaption span{color:var(--mut)} .livechip{color:var(--teal)!important;font-weight:800}
.chart{margin:4px 2px 10px}.crow{display:grid;grid-template-columns:52px 1fr 64px;gap:10px;align-items:center;font-family:var(--mono);font-size:13px;margin:7px 0;color:var(--mut)}
.crow i{display:block;height:10px;border-radius:99px;background:#2a3446;width:var(--w);animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both}
.crow.win{color:var(--ink)} .crow.win i{background:linear-gradient(90deg,var(--teal),#7de8d8);box-shadow:0 0 18px rgba(53,201,184,.45)}
@keyframes grow{from{width:0}to{width:var(--w)}}
.chart p{color:var(--dim);font-size:12px;margin:6px 0 0}
.kpis{border-radius:18px;box-shadow:0 18px 50px rgba(0,0,0,.35)} .kpi{padding:20px} .kpi b{font-size:30px}
h2{font-size:clamp(28px,4vw,38px);letter-spacing:-.03em;margin-top:52px}
.console,.perks{border-radius:20px;box-shadow:0 24px 60px rgba(0,0,0,.4)}
.rrow{transition:.2s}.rrow:hover{background:rgba(233,166,58,.05);transform:translateX(3px)}
@media(max-width:560px){.hero{padding-top:34px}.heroart figcaption{font-size:11px;left:8px;bottom:8px;padding:6px 9px}nav .links{gap:12px;font-size:13px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
'''
if 'premium v2' not in s:
    s=s.replace('</style>',css+'</style>')
open(p,'w').write(s); print(len(s))
