"""Builds the page that the intro video is filmed from (tools/video/build/video.html).
Prices, page counts, timelines, the care plan price, the phone number and the reply time come from
data/offers.json, and the phone sample's styles come from assets/styles.css, so a re-render picks up changes.
Run: python3 tools/video/gen.py && python3 tools/video/audio.py && python3 tools/video/film.py"""
import re, os, json, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
os.makedirs(HERE + "/build", exist_ok=True)
O = json.load(open(ROOT + "/data/offers.json"))
font = base64.b64encode(open(ROOT + "/assets/fonts/montserrat.woff2", "rb").read()).decode()
css = open(ROOT + "/assets/styles.css").read()
phone_css = "\n".join(l for l in css.splitlines() if re.match(r"\.(phone\{|ps[,\[{-])", l)).replace("transition:background-color .3s var(--ease),color .3s var(--ease)", "")
assert ".ps-foot" in phone_css and "--p-bg" in phone_css, "phone sample styles not found in assets/styles.css"
PK = {p["key"]: p for p in O["packages"]}
money = lambda n: "${:,}".format(n)
pages = lambda p: p["pages"].split(" (")[0] + " pages"
CARE = money(min(c["monthly"] for c in O["carePlans"]))
PHONE = O["business"]["phoneDisplay"]; REPLY = O["business"]["replyTime"]
def pcard(i, key):
    p = PK[key]; pop = p.get("popular")
    pr = price("pr%d" % i, money(p["price"]))
    if p.get("priceFrom"): pr = pr.replace('<div class="price" id="pr%d">' % i, '<div class="price" id="pr%d"><span class="from">from</span>' % i)
    return '<div class="card%s an" id="p%d">%s<h3>%s</h3>%s<p>%s<br>%s</p></div>' % (" pop" if pop else "", i, '<span class="tag">Most popular</span>' if pop else "", p["name"], pr, pages(p), p["timeline"])
MARK = '''<svg class="mark" viewBox="0 0 64 64"><rect x="4" y="8" width="56" height="48" rx="9" fill="#EDEAE6"/><rect x="4" y="20" width="56" height="2.5" fill="#151515"/><circle cx="13" cy="14.5" r="2.2" fill="#151515"/><circle cx="20" cy="14.5" r="2.2" fill="#151515"/><circle cx="27" cy="14.5" r="2.2" fill="#151515"/><path transform="translate(17.44 46.74)" d="M7.69 0.28Q6.03 0.28 4.62 -0.25Q3.22 -0.78 2.18 -1.76Q1.15 -2.74 0.57 -4.07Q0 -5.4 0 -7Q0 -8.6 0.57 -9.93Q1.15 -11.26 2.19 -12.24Q3.22 -13.22 4.63 -13.75Q6.04 -14.28 7.69 -14.28Q9.63 -14.28 11.16 -13.6Q12.69 -12.93 13.71 -11.64L11.19 -9.36Q10.52 -10.16 9.71 -10.59Q8.89 -11.01 7.89 -11.01Q7.03 -11.01 6.32 -10.73Q5.6 -10.44 5.09 -9.91Q4.57 -9.38 4.28 -8.64Q4 -7.9 4 -7Q4 -6.1 4.28 -5.36Q4.57 -4.62 5.09 -4.09Q5.6 -3.56 6.32 -3.27Q7.03 -2.99 7.89 -2.99Q8.89 -2.99 9.71 -3.41Q10.52 -3.84 11.19 -4.64L13.71 -2.36Q12.69 -1.09 11.16 -0.41Q9.63 0.28 7.69 0.28ZM22.92 0.28Q21.25 0.28 19.83 -0.25Q18.42 -0.78 17.39 -1.76Q16.35 -2.74 15.77 -4.07Q15.2 -5.4 15.2 -7Q15.2 -8.6 15.77 -9.93Q16.35 -11.26 17.4 -12.24Q18.44 -13.22 19.87 -13.75Q21.29 -14.28 23 -14.28Q24.97 -14.28 26.53 -13.62Q28.09 -12.96 29.12 -11.73L26.59 -9.44Q25.88 -10.23 25.04 -10.62Q24.21 -11.01 23.2 -11.01Q22.3 -11.01 21.56 -10.73Q20.82 -10.44 20.3 -9.91Q19.77 -9.38 19.48 -8.65Q19.2 -7.91 19.2 -7Q19.2 -6.12 19.48 -5.38Q19.77 -4.64 20.3 -4.11Q20.82 -3.57 21.55 -3.28Q22.27 -2.99 23.15 -2.99Q24.04 -2.99 24.87 -3.28Q25.71 -3.57 26.57 -4.28L28.8 -1.5Q27.59 -0.64 26.01 -0.18Q24.44 0.28 22.92 0.28ZM28.8 -1.5 25.29 -2.01V-7.3H28.8Z" fill="#151515"/></svg>'''
LOCK = f'<div class="lock">{MARK}<span><b>CALLES</b> GROUP</span></div>'
CHECK = '<svg class="ck" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#EDEAE6"/><path d="M6.5 12.5l3.6 3.6 7.4-8" fill="none" stroke="#151515" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def price(pid, s):
    out = ""
    for ch in s:
        if ch.isdigit():
            d = int(ch); n = 20 + d
            out += '<span class="dg"><span class="strip" data-n="%d">%s</span></span>' % (n, "".join("<i>%d</i>" % (k % 10) for k in range(n + 1)))
        else: out += "<span class='pc'>%s</span>" % ch
    return '<div class="price" id="%s">%s</div>' % (pid, out)

html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Montserrat";src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:100 900}}
:root{{--bg:#151515;--band:#1A1918;--surface:#1E1E1E;--field:#121212;--line:#2E2C29;--line-2:#45413B;--ink:#EDEAE6;--muted:#A8A49E;--accent:#EDEAE6;--loss:#FF7A6E;--hot:#FF8A1F;--on-hot:#1A1206;--font:"Montserrat";--ease:ease}}
*,*::before,*::after{{box-sizing:border-box}}
html,body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:var(--bg);color:var(--ink);font:500 16px/1.4 Montserrat;-webkit-font-smoothing:antialiased}}
h1,h2,p{{margin:0}} h1,h2{{font-weight:700;letter-spacing:-.022em;line-height:1.1}}
.sc{{position:absolute;inset:0;visibility:hidden}} .sc>*,.an{{will-change:transform,opacity}}
.muted{{color:var(--muted)}}
.mark{{display:block}} .lock{{display:flex;align-items:center;gap:.42em;font-size:60px;letter-spacing:.02em;font-weight:500;line-height:1}} .lock b{{font-weight:800}} .lock .mark{{width:1.5em;height:1.5em}}
.corner{{position:absolute;right:140px;top:96px;font-size:34px}}
/* 1 */
.s1l{{position:absolute;left:140px;top:330px;display:grid;gap:44px}} .s1l h1{{font-size:98px}}
.serp{{position:absolute;left:1220px;top:226px;width:560px;display:grid;gap:18px}}
.sbar{{height:96px;border-radius:48px;background:var(--surface);border:2px solid var(--line-2);display:flex;align-items:center;gap:20px;padding:0 34px;font-size:40px;font-weight:600}}
.sbar svg{{width:40px;height:40px;flex:none}} .caret{{width:4px;height:1.1em;background:var(--ink);display:inline-block;margin-left:4px;vertical-align:-.16em}}
.res{{height:116px;border-radius:16px;border:2px solid var(--line);background:var(--band);display:flex;align-items:center;justify-content:space-between;padding:0 28px}}
.rl{{display:grid;gap:14px;width:290px}} .sk{{display:block;height:18px;border-radius:9px;background:var(--line-2)}} .sk.t{{height:12px;background:var(--line);width:62%}}
.callbtn{{font-size:32px;font-weight:700;border:2px solid var(--line-2);border-radius:12px;padding:12px 26px;color:var(--muted)}}
.callbtn.hit{{background:var(--accent);color:#151515;border-color:var(--accent)}}
.res.miss{{border:2.5px dashed var(--loss);background:transparent;font-size:36px;font-weight:700}} .res.miss em{{font-style:normal;color:var(--loss)}}
.ctr{{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;text-align:center}}
#s1b h1{{font-size:108px}} #s1b em{{font-style:normal;color:var(--loss)}}
/* 2 */
#s2 .lock{{margin-bottom:70px}} #s2 h1{{font-size:144px;line-height:1.04}} #s2 p{{font-size:46px;margin-top:56px;line-height:1.4}}
/* 3 */
.s3l{{position:absolute;left:140px;top:150px;width:940px}} .s3l h2{{font-size:98px}}
.lab{{font-size:36px;font-weight:600;color:var(--muted);margin:74px 0 18px}}
.field{{height:124px;border-radius:16px;background:var(--field);border:2px solid var(--line-2);display:flex;align-items:center;padding:0 36px;font-size:58px;font-weight:600;width:820px}}
.field.on{{border-color:var(--accent)}}
.swl{{font-size:36px;font-weight:600;color:var(--muted);margin:60px 0 22px}} .swl b{{color:var(--ink)}}
.swr{{display:flex;gap:26px}} .sw{{width:92px;height:92px;border-radius:50%;border:3px solid var(--line-2);background:linear-gradient(135deg,var(--p-bg) 50%,var(--p-ac) 50%)}}
.sw.on{{border-color:var(--bg);outline:4px solid var(--accent)}}
.phwrap{{position:absolute;left:1206px;top:56px;transform-origin:0 0}} .phone{{width:312px!important}}
{phone_css}
/* 4 + 5 */
.ttl{{position:absolute;left:140px;top:120px;font-size:88px}}
.cards{{position:absolute;left:140px;right:140px;top:316px;display:grid;grid-template-columns:repeat(3,1fr);gap:40px}}
.card{{border:2.5px solid var(--line-2);border-radius:20px;padding:52px 40px;background:var(--bg);position:relative}} .card.lit{{border-color:var(--accent)}}
.num{{width:96px;height:96px;border-radius:50%;background:var(--accent);color:#151515;display:grid;place-items:center;font-size:50px;font-weight:800}}
.card h3{{font-size:52px;font-weight:700;letter-spacing:-.02em;line-height:1.1;margin:40px 0 22px}} .card p{{font-size:40px;line-height:1.34;color:var(--muted)}}
.rows{{position:absolute;left:140px;right:140px;top:292px}} .row{{display:flex;align-items:center;gap:52px;padding:36px 0;border-top:2px solid var(--line-2)}} .row:last-child{{border-bottom:2px solid var(--line-2)}} .row h3{{font-size:68px;font-weight:700;letter-spacing:-.02em;line-height:1.1;margin:0}} .row p{{font-size:46px;line-height:1.3;color:var(--muted);margin-top:12px}} .row .num{{width:112px;height:112px;font-size:56px;flex:none;background:transparent;color:var(--ink);border:3px solid var(--line-2)}} .row.lit .num{{background:var(--accent);color:#151515;border-color:var(--accent)}}
#s5 .cards{{top:336px}} #s5 .card{{padding:46px 44px 44px}} #s5 .card h3{{font-size:50px;margin:0 0 6px}} #s5 .card p{{font-size:36px}}
.price{{font-size:112px;font-weight:700;letter-spacing:-.03em;line-height:1.16;height:1.16em;display:flex;align-items:flex-end;margin:10px 0 18px;white-space:nowrap}}
.dg{{display:inline-block;height:1.16em;overflow:hidden}} .strip{{display:block}} .strip i{{display:block;font-style:normal;height:1.16em;text-align:center}} .pc{{display:inline-block;height:1.16em}}
.from{{font-size:40px;font-weight:600;color:var(--muted);letter-spacing:0;margin-right:14px;align-self:center;padding-top:26px}}
.tag{{position:absolute;top:-26px;left:40px;background:var(--hot);color:var(--on-hot);font-size:30px;font-weight:800;border-radius:10px;padding:8px 18px}}
.card.pop{{border-color:var(--accent);box-shadow:0 0 0 7px var(--bg),0 0 0 9px var(--line-2)}}
.care{{position:absolute;left:140px;top:820px;font-size:50px;font-weight:600}} .care b{{font-weight:800}}
/* 6 */
.s6l{{position:absolute;left:140px;top:196px;right:140px}} .s6l h2{{font-size:112px}} .s6l>p{{font-size:48px;margin-top:34px;color:var(--muted)}}
.list{{display:grid;gap:38px;margin-top:84px}} .li{{display:flex;align-items:center;gap:26px;font-size:50px;font-weight:600}} .ck{{width:64px;height:64px;flex:none}}
#s7 .lock{{margin-bottom:64px}} #s7 h2{{font-size:92px;line-height:1.12}}
.btn{{margin-top:70px;background:var(--accent);color:#151515;font-size:58px;font-weight:800;border-radius:18px;padding:34px 76px;letter-spacing:-.01em}}
.contact{{margin-top:54px;font-size:60px;font-weight:700;display:flex;gap:44px;align-items:center}} .contact i{{width:12px;height:12px;border-radius:50%;background:var(--line-2)}}
</style></head><body>

<section class="sc" id="s1">
  <div class="s1l"><h1 id="l1">People search.</h1><h1 id="l2">Can’t find you.</h1><h1 id="l3">Call the next guy.</h1></div>
  <div class="serp">
    <div class="sbar an" id="sb"><svg viewBox="0 0 24 24" fill="none" stroke="#A8A49E" stroke-width="2.4" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="7"/><path d="M16 16l5.5 5.5"/></svg><span><span id="q"></span><i class="caret" id="qc"></i></span></div>
    <div class="res an" id="r1"><div class="rl"><b class="sk" style="width:88%"></b><b class="sk t"></b></div><span class="callbtn" id="cb">Call</span></div>
    <div class="res an" id="r2"><div class="rl"><b class="sk" style="width:70%"></b><b class="sk t"></b></div><span class="callbtn">Call</span></div>
    <div class="res an" id="r3"><div class="rl"><b class="sk" style="width:80%"></b><b class="sk t"></b></div><span class="callbtn">Call</span></div>
    <div class="res miss an" id="r4"><span>Your business</span><em>Not found</em></div>
  </div>
</section>
<section class="sc" id="s1b"><div class="ctr"><h1 id="st1">Right now you’re <em>losing jobs</em></h1><h1 id="st2">you never hear about.</h1></div></section>

<section class="sc" id="s2"><div class="ctr"><div class="an" id="lk2">{LOCK}</div><h1 id="hd1">Your website should</h1><h1 id="hd2">pull its weight.</h1><p class="muted an" id="sub2">Websites for contractors and local businesses.<br>Based in Elgin, IL. Serving Chicagoland.</p></div></section>

<section class="sc" id="s3">
  <div class="s3l"><h2 class="an" id="h3">Built around<br>your business.</h2>
    <div class="an" id="f3"><p class="lab">Your business name</p><div class="field" id="fld"><span id="nm"></span><i class="caret" id="nc"></i></div></div>
    <div class="an" id="sw3"><p class="swl">Colors: <b id="swn">Daylight</b></p><div class="swr">{"".join('<span class="sw" data-pal="%d"></span>' % i for i in range(6))}</div></div>
  </div>
  <div class="phwrap an" id="ph"><div class="phone"><div class="ps" id="ps" data-pal="0">
      <div class="ps-bar"><b class="ps-name" id="psName">Your Business Name</b><span class="ps-menu"></span></div>
      <div class="ps-hero"><p class="ps-kicker">Roofing in Elgin, IL</p><p class="ps-h">Roof repair and replacement, done right the first time.</p>
        <div class="ps-cta"><span class="ps-call">Call now</span><span class="ps-quote">Free estimate</span></div></div>
      <div class="ps-photo">Your job photos go here</div>
      <ul class="ps-svc"><li>Roof replacement</li><li>Storm damage repair</li><li>Gutters and siding</li></ul>
      <p class="ps-rev"><span class="ps-stars">&#9734;&#9734;&#9734;&#9734;&#9734;</span><span>Your Google reviews show here</span></p>
      <p class="ps-foot">Serving Elgin and nearby towns</p>
  </div></div></div>
</section>

<section class="sc" id="s4"><h2 class="ttl an" id="t4">Here’s how it goes.</h2><div class="corner an" id="c4">{LOCK}</div>
  <div class="rows">
    <div class="row an" id="k1"><div class="num">1</div><div><h3>Free quote call</h3><p>20 minutes. You get a plan and a flat price.</p></div></div>
    <div class="row an" id="k2"><div class="num">2</div><div><h3>You see it first</h3><p>Nothing goes live until you approve it.</p></div></div>
    <div class="row an" id="k3"><div class="num">3</div><div><h3>Launch</h3><p>On a domain in your name. It’s yours.</p></div></div>
  </div></section>

<section class="sc" id="s5"><h2 class="ttl an" id="t5">Flat prices. In writing.</h2><div class="corner an" id="c5">{LOCK}</div>
  <div class="cards">
    {pcard(1, "launch")}
    {pcard(2, "growth")}
    {pcard(3, "premium")}
  </div>
  <p class="care an" id="care">Care plans from <b>{CARE} a month</b>. Hosting included.</p></section>

<section class="sc" id="s6"><div class="s6l"><h2 class="an" id="h6">You work with me directly.</h2><p class="an" id="s6p">I’m Andrew Calles. Calles Group is me, based in Elgin.</p>
  <div class="list"><div class="li an" id="i1">{CHECK}Replies {REPLY}</div><div class="li an" id="i2">{CHECK}A flat price in writing</div><div class="li an" id="i3">{CHECK}Your domain stays in your name</div><div class="li an" id="i4">{CHECK}Hablo español</div></div></div></section>

<section class="sc" id="s7"><div class="ctr"><div class="an" id="lk7">{LOCK}</div><h2 class="an" id="h7a">Your business is good.</h2><h2 class="an" id="h7b">Let’s make it look that way.</h2><div class="btn an" id="b7">Book a free call</div><div class="contact an" id="ct7"><span>{PHONE}</span><i></i><span>callesgroup.com</span></div></div></section>

<script>
const $=id=>document.getElementById(id), cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const eo=x=>1-Math.pow(1-cl(x),3), bk=x=>{{x=cl(x);const c=1.70158,d=c+1;return 1+d*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
// scene boundaries (seconds). 100 bpm: one bar = 2.4 s
const T={{s1:[0,4.8],s1b:[4.8,7.2],s2:[7.2,12],s3:[12,19.2],s4:[19.2,26.4],s5:[26.4,31.2],s6:[31.2,36],s7:[36,1e9]}};
let END=0;
function rise(id,t,a,dy=50,d=.6){{const el=$(id),p=eo((t-a)/d),o=cl((t-a)/(d*.55))*(1-cl((t-(END-.3))/.3));el.style.opacity=o.toFixed(3);el.style.transform=`translateY(${{((1-p)*dy).toFixed(2)}}px)`}}
function pop(id,t,a,d=.5){{const el=$(id),p=bk((t-a)/d),o=cl((t-a)/(d*.4))*(1-cl((t-(END-.3))/.3));el.style.opacity=o.toFixed(3);el.style.transform=`scale(${{(.86+.14*p).toFixed(4)}})`}}
const type=(s,t,a,cps)=>s.slice(0,Math.floor(cl((t-a)*cps,0,s.length)));
const PAL=["Daylight","Ember","Evergreen","Barn red","Harbor","Glacier"];
function seek(t){{
  for(const k in T){{const on=t>=T[k][0]&&t<T[k][1];$(k).style.visibility=on?"visible":"hidden"}}
  const blink=(Math.floor(t*2.5)%2)?0:1;
  // 1 problem
  END=T.s1[1]; rise("sb",t,.1,30); $("q").textContent=type("roofer near me",t,.3,16); $("qc").style.opacity=t<1.3?1:blink;
  rise("l1",t,.6); rise("r1",t,1.3,30,.45); rise("r2",t,1.42,30,.45); rise("r3",t,1.54,30,.45);
  rise("l2",t,1.8); pop("r4",t,1.8);
  rise("l3",t,3.0); $("cb").className="callbtn"+(t>=3.0?" hit":""); $("cb").style.transform=`scale(${{(1+.16*Math.sin(Math.PI*cl((t-3)/.35))).toFixed(3)}})`;
  END=T.s1b[1]; rise("st1",t,4.8,60); rise("st2",t,5.25,60);
  // 2 headline
  END=T.s2[1]; rise("lk2",t,7.2,30); rise("hd1",t,7.5,70,.7); rise("hd2",t,7.75,70,.7); rise("sub2",t,9.0,30);
  // 3 phone demo
  END=T.s3[1]; rise("h3",t,12.0); rise("f3",t,12.3,40); rise("sw3",t,13.9,40);
  $("ph").style.opacity=(cl((t-12)/.4)*(1-cl((t-(END-.3))/.3))).toFixed(3); $("ph").style.transform=`translateY(${{((1-eo((t-12)/.8))*90).toFixed(2)}}px) scale(1.74)`;
  const nm=type("Garcia Roofing",t,12.75,11); $("nm").textContent=nm; $("psName").textContent=nm||"Your Business Name"; $("nc").style.opacity=(t>12.6&&t<14.1)?1:(t<14.6?blink:0); $("fld").className="field"+(t>12.6&&t<14.6?" on":"");
  const pal=t<14.4?0:t<15.6?1:t<16.8?2:4; $("ps").dataset.pal=pal; $("swn").textContent=PAL[pal];
  document.querySelectorAll(".sw").forEach((e,i)=>e.className="sw"+(i==pal?" on":""));
  const lastSw=[14.4,15.6,16.8].filter(x=>x<=t).pop(); if(lastSw!==undefined)$("ph").style.transform+=` scale(${{(1+.018*Math.sin(Math.PI*cl((t-lastSw)/.3))).toFixed(4)}})`;
  // 4 steps
  END=T.s4[1]; rise("t4",t,19.2); rise("c4",t,19.2,0); [19.8,21.6,23.4].forEach((a,i)=>{{rise("k"+(i+1),t,a,60); const cur=t>=a&&(i==2||t<[21.6,23.4][i]); $("k"+(i+1)).className="row an"+(cur?" lit":"")}});
  // 5 prices
  END=T.s5[1]; rise("t5",t,26.4); rise("c5",t,26.4,0); ["p1","p2","p3"].forEach((id,i)=>rise(id,t,26.7+i*.12,60));
  document.querySelectorAll(".price").forEach((pr,j)=>pr.querySelectorAll(".strip").forEach((s,i)=>{{const n=+s.dataset.n,p=eo((t-(27.0+j*.1+i*.12))/1.15);s.style.transform=`translateY(${{(-p*n*1.16).toFixed(4)}}em)`}}));
  document.querySelectorAll("#s5 .card:not(.pop)").forEach(e=>e.classList.toggle("lit",t>=28.5&&t<29.1));
  rise("care",t,29.4,40);
  // 6 trust
  END=T.s6[1]; rise("h6",t,31.2,60); rise("s6p",t,31.8,36); [32.4,33.0,33.6,34.2].forEach((a,i)=>rise("i"+(i+1),t,a,36,.5));
  // 7 call to action (holds)
  END=1e9; rise("lk7",t,36.0,30); rise("h7a",t,36.3,60); rise("h7b",t,36.6,60); pop("b7",t,37.4); rise("ct7",t,38.0,30);
}}
window.seek=seek; seek(0);
</script></body></html>'''
open(HERE + "/build/video.html", "w").write(html)
print("ok", len(html))
