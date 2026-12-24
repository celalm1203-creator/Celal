import json,html,sys
D=json.load(open('shots.json'));e=html.escape;T={'V':'Video','S':'Şəkil','R':'Əsl arxiv fotosu','C':'Claude hazırlayır'}
HAVE={'S1_04','S1_05','S1_06','S4_05','S5_08'};A=[s for o in D for s in o['k']];n=lambda t:sum(s['t']==t for s in A)
def btn(x,l): return f'<button data-c="{e(x)}">{l}</button>'
def shot(s):
    t=s['t']
    if t=='C': return f'<div class="shot C"><div class="id">Claude</div><div><p class="az">{e(s["az"])}</p><p class="mut">Bunu axtarma, özüm düzəldirəm.</p></div></div>'
    h=f'<div class="shot {t}"><div class="id">{s["id"]}<span>{T[t]}</span><span class="mut">səsdə {s["s"]:.0f} san</span></div><div><p class="az">{e(s["az"])}</p><p class="mut" lang="de">„{e(s["cue"])} …“</p>'
    if s['id'] in HAVE: h+='<p class="have">Bunun şəklini artıq göndərmisən. Tapmasan, onu işlədəcəyəm.</p>'
    h+=f'<p><b>Axtar:</b> {e(s["q"])} {btn(s["q"].split(", ")[0],"Axtarışı kopyala")}</p>'
    if s['p']: h+=f'<p><b>{"Tapılmasa, Leonardo" if t=="R" else "Və ya Leonardo"}:</b> {e(s["p"])} {btn(s["p"],"Promptu kopyala")}</p>'
    else: h+='<p class="mut">Burada AI işlətmə, real insan və real hadisədir. Tapmasan, boş burax.</p>'
    if s['m']: h+=f'<p><b>Hərəkət:</b> {e(s["m"])} {btn(s["m"],"Hərəkəti kopyala")}</p>'
    return h+'</div></div>'
nav=''.join(f'<a href="#s{o["i"]}">{o["i"]}</a>' for o in D)
body=''.join(f'<section id="s{o["i"]}"><h2>S{o["i"]}. {e(o["h"])}</h2><p class="mut">Səs {o["d"]:.0f} saniyə, tapmalı olduğun {sum(s["t"]!="C" for s in o["k"])} fayl</p>'+''.join(map(shot,o['k']))+'</section>' for o in D)
open('index.html','w').write('''<!DOCTYPE html><html lang="az"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ruhrgebiet çəkiliş planı</title>
<meta name="claude:search" content="Shot list for a ten-minute German documentary video about the Ruhr coal region, with an Azerbaijani interface. Every photo and video clip to find has a file name such as S1_01, search words and a Leonardo prompt with copy buttons. White page with a red header; also called a storyboard or asset list.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sofia+Sans+Condensed:wght@800&family=Instrument+Sans:wght@400;600&display=swap">
<style>:root{color-scheme:light dark;--bg:light-dark(#fff,#141210);--ink:light-dark(#151311,#f3efeb);--mut:light-dark(#625c56,#aaa29a);--line:light-dark(#d9d4cf,#3a3531);--red:light-dark(#c9300c,#ff6a43);--soft:light-dark(#f3f0ed,#201d1a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}*{box-sizing:border-box;min-width:0}html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Instrument Sans","DejaVu Sans",sans-serif;overflow-x:clip}h1,h2{font-family:"Sofia Sans Condensed","DejaVu Sans Condensed",sans-serif;font-weight:800;line-height:1.05;margin:0}h1{font-size:clamp(36px,7vw,52px)}h2{font-size:30px}
header{background:#c9300c;color:#fff;padding:36px 0}header p{max-width:60ch;margin:12px 0 0}.in{max-width:1000px;margin:auto;padding:0 16px}nav{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:2}nav .in{display:flex;overflow-x:auto}nav a{flex:none;min-width:44px;height:48px;display:grid;place-items:center;color:inherit;font-weight:600;text-decoration:none}
section{padding:36px 0 0}li{margin:6px 0;max-width:70ch}ol{padding-left:22px}.mut{color:var(--mut);font-size:14px}.shot{display:grid;grid-template-columns:104px minmax(0,1fr);gap:14px;border-top:1px solid var(--line);padding:14px 0;break-inside:avoid}.shot p{margin:0 0 7px;overflow-wrap:anywhere;max-width:78ch}.id{font-weight:600;font-size:19px}.id span{display:block;font-size:14px}.V .id span:first-child{color:var(--red)}.az{font-weight:600;font-size:17px}.have{background:var(--soft);padding:6px 10px}.C{background:var(--soft);padding-inline:10px}.C .id{font-size:15px}
button{font:600 14px "Instrument Sans",sans-serif;min-height:44px;padding:0 12px;border:1px solid var(--ink);background:none;color:inherit;cursor:pointer;margin:4px 0;display:block}:focus-visible{outline:3px solid var(--red)}
@media print{nav,button{display:none!important}body{font-size:11.5px}h1{font-size:34px}h2{font-size:21px;break-after:avoid}h2+p{break-after:avoid}header{padding:20px 0;print-color-adjust:exact;-webkit-print-color-adjust:exact}section{padding-top:20px}.shot{padding:8px 0;grid-template-columns:92px minmax(0,1fr)}.shot p{margin-bottom:3px}.az{font-size:12.5px}.id{font-size:15px}.id span,.mut{font-size:10.5px}}</style></head><body>
<header><div class="in"><h1>Ruhrgebiet: tapmalı olduğun görüntülər</h1><p>NNN fayl: VVV video, SSS şəkil, RRR əsl arxiv fotosu. Bundan başqa CCC xəritə və rəqəm səhnəsini Claude hazırlayır.</p></div></header><nav aria-label="Hissələr"><div class="in">NAV</div></nav><main class="in"><section><h2>Qaydalar</h2><ol>
<li><b>Ad:</b> hər faylı siyahıdakı adla saxla: S1_01.mp4, S1_02.jpg. Şəkil əvəzinə video da ola bilər, əksinə də. Ad eyni qalsın.</li>
<li><b>Ölçü:</b> eninə (16:9). Video ən azı 1080p və 5 saniyə, şəklin eni ən azı 1920 piksel.</li>
<li><b>Haradan:</b> Pexels, Pixabay (müasir video və şəkil), Wikimedia Commons (köhnə foto). Başqasının YouTube videosundan və Google-dan təsadüfi şəkil götürmə, kanala şikayət gələ bilər.</li>
<li><b>Arxiv fotosu:</b> Commons səhifəsinin linkini saxla və zipə "linkler.txt" kimi qoy. Çoxunda müəllifin adını yazmaq şərtdir.</li>
<li><b>Tapmadın:</b> Leonardo promptunu işlət və ya boş burax. Bir neçə boşluğu xəritə və yazı ilə özüm dolduraram.</li></ol></section>BODY<p class="mut" style="padding:24px 0">Hamısını bir zipə yığ və göndər. Hissə-hissə də göndərə bilərsən.</p></main>
<script>{document.addEventListener('click',async ev=>{const b=ev.target.closest('[data-c]');if(!b)return;const w=b.dataset.w||(b.dataset.w=b.textContent);try{await navigator.clipboard.writeText(b.dataset.c);b.textContent='Kopyalandı'}catch{b.textContent='Alınmadı, əllə seç'}setTimeout(()=>b.textContent=w,1400)})}</script></body></html>'''.replace('NNN',str(n('V')+n('S')+n('R'))).replace('VVV',str(n('V'))).replace('SSS',str(n('S'))).replace('RRR',str(n('R'))).replace('CCC',str(n('C'))).replace('NAV',nav).replace('BODY',body))
