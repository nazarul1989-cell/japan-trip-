import json, html, math, os
SCR = '/tmp/claude-0/s/106372746455/scratchpad'
PRJ = '/home/user/japan-trip-/korea-10-tips'
DUR = 149.0
W, H = 1080, 1920

groups = json.load(open(f'{SCR}/caption_groups.json'))
words = [w for g in groups for w in g]
def at(t, after=0.0):
    for x in words:
        if x['start'] >= after and t.lower() in x['text'].lower():
            return round(x['start'], 3)
    raise KeyError(t)

# ---------------- shots ----------------
shots = []
for i, line in enumerate(open(f'{SCR}/shots.txt')):
    s, d, c = line.split()
    shots.append((i, float(s), float(d), c))
# last shot holds to the end
i, s, d, c = shots[-1]; shots[-1] = (i, s, round(DUR - s, 3), c)

# sections (tip starts = "Nombor" segment starts in tight VO)
segs = json.load(open(f'{SCR}/vo_tight_words.json'))
tip_starts = [round(sg['s'], 2) for sg in segs if sg['t'].lower().startswith('nompo')]
assert len(tip_starts) == 10, tip_starts
OUTRO = 132.0
tip_ends = tip_starts[1:] + [OUTRO]
TITLES = ["Google Maps tak berapa nak boleh pakai!", "Kena ada kad T-money!", "Makanan halal kena rancang!",
          "Musim sejuk bukan sejuk biasa!", "Convenience store memang merata!", "Tak perlu bagi tip!",
          "Jangan lupa travel adapter!", "Shopping boleh dapat Tax Refund!", "Jangan terlepas train terakhir!",
          "Download Papago!"]

NIGHT={'6574','6703','6553','6557','6992','6993','6997','6998','6999','7004','7005','7006','7007','7008','7009','7010','7011','7012','7013','7014','7017','7018','7021','7049','6704'}
# ---------------- root ----------------
vids = []
for i, s, d, c in shots:
    vids.append(f'''        <video id="v{i:02d}" class="clip shot {'night' if c in NIGHT else 'day'}" src="assets/shots/s{i:02d}_{c}.mp4" data-start="{s}" data-duration="{d}" data-media-start="0.3" data-track-index="0" muted playsinline style="z-index:{i+1}"></video>''')

sfx = []
def S(name, t, vol, sid=None):
    sfx.append((t, name, vol))
S('impact-bass-1', 0.05, 0.9); S('whoosh-cinematic', 0.0, 0.5)
for t in [1.2, 2.3, 3.4, 4.6, 5.5, 7.1]: S('whoosh-short', t - 0.08, 0.35)
S('whoosh', 5.0, 0.4)
S('glitch-1', 8.65, 0.55); S('glitch-2', 9.55, 0.4)
S('chime', 11.55, 0.45)
S('riser', 12.0, 0.3)
S('impact-bass-2', at('10', 12), 0.6)
for k, t in enumerate(tip_starts):
    S('whoosh-cinematic', t - 0.15, 0.45)
    S('impact-bass-2', t + 0.12, 0.35)
callouts = []  # (id, start, end, html)
def C(cid, t0, t1, inner, cls=''):
    callouts.append((cid, round(t0, 3), round(t1, 3), inner, cls))
    S('pop', t0, 0.45)
C('c-google', at('Google', 19), 21.8, '<span class="chip bad"><b class="x">&#10005;</b> Google Maps</span>')
C('c-naver', at('Naver', 20), tip_ends[0] - 0.2, '<span class="chip naver"><b class="n">N</b> Naver Map</span>')
C('c-tmoney', at('T-money', 28), 31.7, '<div class="tcard"><span class="t1">T</span><span class="t2">money</span><span class="tchip"></span></div>', 'big')
C('c-ride', at('subway', 31), tip_ends[1] - 0.2, '<span class="chip">Subway</span><span class="chip">Bas</span><span class="chip">Train</span>')
C('c-itaewon', at('Itaewon', 45), tip_ends[2] - 0.2, '<span class="chip pin"><b class="p"></b> Itaewon</span><span class="sub">Banyak pilihan halal</span>')
C('c-month', at('Disember', 53), 58.9, '<span class="chip ice">Disember &#8594; Februari</span>')
for k, (t, label) in enumerate([('thermal', 'Thermal'), ('glove', 'Glove'), ('scarf', 'Scarf'), ('kasut', 'Kasut')]):
    C(f'c-w{k}', at(t, 59), tip_ends[3] - 0.2, f'<span class="chip ice">{label}</span>', f'stack s{k}')
for k, (t, label) in enumerate([('CU', 'CU'), ('GS25', 'GS25'), ('7-Eleven', '7-Eleven')]):
    C(f'c-s{k}', at(t, 65), 72.7, f'<span class="chip store">{label}</span>', f'row r{k}')
C('c-warn', at('bukan', 72), tip_ends[4] - 0.2, '<span class="chip warn">&#9888; Bukan semua halal</span>')
C('c-notip', at('tip', 76.5), 80.8, '<div class="stamp">NO<br>TIP</div>', 'big')
C('c-bil', at('bil', 80), tip_ends[5] - 0.2, '<span class="chip">Bayar ikut bil saja</span>')
C('c-plug', at('plug', 88), 92.3, '<div class="plug"><i></i><i></i></div><span class="chip">2 pin bulat</span>', 'big')
C('c-cas', at('hotel', 92), tip_ends[6] - 0.2, '<span class="chip warn">Telefon tak boleh cas!</span>')
C('c-taxfree', at('Tax', 103), 105.6, '<div class="taxfree">TAX<br>FREE</div>', 'big')
C('c-resit', at('resit', 105), tip_ends[7] - 0.2, '<span class="chip">Simpan resit &#10003;</span>')
C('c-24', at('24', 112), 116.9, '<span class="chip bad"><b class="x">&#10005;</b> 24 jam</span><span class="sub">Semak train terakhir</span>')
C('c-taxi', at('teksi', 118), tip_ends[8] - 0.2, '<span class="chip warn">Teksi = mahal!</span>')
C('c-papago', at('translate', 127), tip_ends[9] - 0.2, '<div class="tr"><span>안녕하세요</span><b>&#8594;</b><span>Hello!</span></div>', 'big')

checklist = ["Naver Map", "Kad T-money", "Rancang makanan halal", "Baju musim sejuk", "Convenience store",
             "Tak perlu tip", "Travel adapter", "Tax refund", "Train terakhir", "Papago"]
CL0 = at('10', 133) - 0.25
for k in range(10): S('click-soft', CL0 + 0.12 + k * 0.24, 0.3)
SHARE = at('share', 143)
S('click', SHARE + 0.35, 0.6); S('notification', SHARE + 0.45, 0.35)
END = at('Jumpa', 145)
S('sparkle', END, 0.5); S('whoosh', END - 0.1, 0.35)
S('riser', 129.8, 0.3)

sfx.sort()
aud = [f'''        <audio id="vo" src="assets/audio/vo.wav" data-start="0" data-duration="{DUR}" data-volume="1" data-track-index="20"></audio>''']
lanes = []
for k, (t, name, vol) in enumerate(sfx):
    dur = 2.5
    lane = 0
    while lane < len(lanes) and lanes[lane] > t: lane += 1
    if lane == len(lanes): lanes.append(0)
    lanes[lane] = t + dur
    aud.append(f'''        <audio id="sfx{k:02d}" src="assets/sfx/{name}.mp3" data-start="{t:.3f}" data-duration="{dur}" data-volume="{vol}" data-track-index="{22+lane}"></audio>''')

# ken burns + punch on cuts + hook shake
kb = []
for i, s, d, c in shots:
    z0, z1 = (1.06, 1.0) if i % 2 else (1.0, 1.07)
    if s < 11.5:
        z0, z1 = 1.14, 1.02
    kb.append(f'      tl.fromTo("#v{i:02d}", {{scale:{z0}}}, {{scale:{z1}, duration:{d}, ease:"none"}}, {s});')
shake = []
import random
rng = random.Random(7)
t = 7.3
while t < 10.3:
    shake.append(f'      tl.to("#stage", {{x:{rng.uniform(-18,18):.1f}, y:{rng.uniform(-14,14):.1f}, rotation:{rng.uniform(-1.2,1.2):.2f}, duration:0.05, ease:"none"}}, {t:.2f});')
    t += 0.06
shake.append('      tl.to("#stage", {x:0, y:0, rotation:0, duration:0.12, ease:"power2.out"}, 10.32);')

flashes = [1.2, 2.3, 3.4, 4.6, 5.5, 7.1, 8.7, 10.3, 11.6] + tip_starts + [OUTRO, END]
fl = [f'      tl.fromTo("#flash", {{opacity:{0.85 if t in tip_starts or t in (OUTRO, END) else 0.45}}}, {{opacity:0, duration:{0.3 if t in tip_starts else 0.16}, ease:"power2.out", immediateRender:false}}, {t});' for t in flashes]

root = f'''<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --ground:#07080c; --ink:#ffffff; --accent:#ffd23f; --font-display:"Montserrat", sans-serif; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); }}
      #root {{ width:100%; height:100%; position:relative; overflow:hidden; font-family:var(--font-display); }}
      #bg {{ position:absolute; inset:0; background:var(--ground); }}
      #stage {{ position:absolute; inset:-30px; overflow:hidden; }}
      #stage video {{ position:absolute; left:30px; top:30px; width:{W}px; height:{H}px; object-fit:cover; transform-origin:50% 50%; }}
      #hf-vignette {{ position:absolute; inset:0; pointer-events:none; z-index:90;
        background: radial-gradient(ellipse at 50% 46%, transparent 52%, rgba(0,0,0,0.42) 100%),
                    linear-gradient(to bottom, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.42) 100%); }}
      #flash {{ position:absolute; inset:0; background:#fff; opacity:0; pointer-events:none; z-index:95; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="bg"></div>
      <div id="stage">
{chr(10).join(vids)}
      </div>
      <div id="hf-vignette"></div>
      <div id="flash"></div>
      <div id="overlays" data-composition-id="overlays" data-composition-src="compositions/overlays.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:100"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:110"></div>
{chr(10).join(aud)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(kb)}
{chr(10).join(shake)}
{chr(10).join(fl)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''

# ---------------- overlays ----------------
def esc(s): return html.escape(s, quote=False)
ov_html = []; ov_js = []
# HOOK
ov_html.append(f'''    <div id="hook" class="clip" data-start="0" data-duration="5.4">
      <div class="hook-in">
        <div class="h1">SEBELUM MAI</div>
        <div class="h2">KOREA</div>
        <div class="h3"><span>WAJIB TAHU 10 BENDA NI!</span></div>
      </div>
    </div>
    <div id="pening" class="clip" data-start="7.2" data-duration="3.3"><div class="pen-in">PENING<br>KEPALA!</div></div>
    <div id="intro" class="clip" data-start="11.5" data-duration="{tip_starts[0]-11.5-0.05:.2f}">
      <div class="intro-in">
        <div class="pill">PANDUAN TRAVEL KOREA</div>
        <div class="big10"><span id="n10">10</span></div>
        <div class="i2">BENDA WAJIB TAHU</div>
      </div>
    </div>''')
ov_js.append('''      tl.fromTo("#hook .h2", {scale:1.1}, {scale:1, duration:0.32, ease:"back.out(2.2)"}, 0);
      tl.fromTo("#hook .h1", {y:-24, opacity:1}, {y:0, opacity:1, duration:0.28, ease:"power3.out"}, 0.12);
      tl.fromTo("#hook .h3", {scale:0.85, opacity:1}, {scale:1, opacity:1, duration:0.34, ease:"back.out(2.5)"}, 0.3);
      tl.to("#hook .hook-in", {y:-14, duration:1.2, ease:"sine.inOut", yoyo:true, repeat:3}, 0.6);
      tl.to("#hook .hook-in", {opacity:0, scale:1.15, filter:"blur(10px)", duration:0.3, ease:"power2.in"}, 5.05);
      tl.fromTo("#pening .pen-in", {scale:2.2, rotation:-14, opacity:0}, {scale:1, rotation:-6, opacity:1, duration:0.28, ease:"back.out(2)"}, 1.4+7.2);
      tl.to("#pening .pen-in", {rotation:-3, duration:0.12, ease:"sine.inOut", yoyo:true, repeat:9}, 1.75+7.2);
      tl.to("#pening .pen-in", {opacity:0, scale:0.6, duration:0.2, ease:"power2.in"}, 3.05+7.2);
      tl.fromTo("#intro .intro-in", {y:80, opacity:0}, {y:0, opacity:1, duration:0.45, ease:"power3.out"}, 11.6);
      tl.to("#intro .intro-in", {y:-16, duration:1.3, ease:"sine.inOut", yoyo:true, repeat:2}, 12.1);''')
ov_js.append(f'''      tl.fromTo("#n10", {{scale:0.2, opacity:0}}, {{scale:1, opacity:1, duration:0.4, ease:"back.out(2.6)"}}, {at('10',12)-0.05});
      tl.to("#intro .intro-in", {{opacity:0, y:-60, duration:0.25, ease:"power2.in"}}, {tip_starts[0]-0.3});''')

# progress bar
dots = ''.join(f'<i id="pd{k}"><b></b></i>' for k in range(10))
ov_html.append(f'''    <div id="prog" class="clip" data-start="{tip_starts[0]}" data-duration="{OUTRO-tip_starts[0]:.2f}"><div class="prog-in">{dots}</div></div>''')
ov_js.append(f'''      tl.fromTo("#prog .prog-in", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:0.4, ease:"power2.out"}}, {tip_starts[0]});''')
for k, t in enumerate(tip_starts):
    ov_js.append(f'''      tl.fromTo("#pd{k} b", {{scaleX:0}}, {{scaleX:1, duration:{tip_ends[k]-t:.2f}, ease:"none"}}, {t});''')

# tip cards
for k, (t0, t1) in enumerate(zip(tip_starts, tip_ends)):
    d = t1 - t0 - 0.05
    ov_html.append(f'''    <div id="tip{k+1}" class="clip tip" data-start="{t0}" data-duration="{d:.2f}">
      <div class="tip-in">
        <div class="tnum"><span class="tl">TIP</span><span class="tn">{k+1:02d}</span></div>
        <div class="ttitle">{esc(TITLES[k])}</div>
      </div>
    </div>''')
    reps = max(1, int((d - 1.2) / 1.5))
    ov_js.append(f'''      tl.fromTo("#tip{k+1} .tnum", {{scale:0.3, opacity:0, rotation:-8}}, {{scale:1, opacity:1, rotation:0, duration:0.42, ease:"back.out(2.4)"}}, {t0+0.05:.2f});
      tl.fromTo("#tip{k+1} .ttitle", {{y:40, opacity:0, clipPath:"inset(0 0 100% 0)"}}, {{y:0, opacity:1, clipPath:"inset(0 0 0% 0)", duration:0.45, ease:"power3.out"}}, {t0+0.25:.2f});
      tl.to("#tip{k+1} .tip-in", {{y:-14, duration:1.5, ease:"sine.inOut", yoyo:true, repeat:{reps}}}, {t0+0.7:.2f});
      tl.to("#tip{k+1} .tnum", {{rotation:2, duration:1.5, ease:"sine.inOut", yoyo:true, repeat:{reps}}}, {t0+0.7:.2f});
      tl.to("#tip{k+1} .tip-in", {{opacity:0, scale:0.92, duration:0.22, ease:"power2.in"}}, {t1-0.3:.2f});''')

# callouts
for cid, a, b, inner, cls in callouts:
    ov_html.append(f'''    <div id="{cid}" class="clip co {cls}" data-start="{a}" data-duration="{b-a:.2f}"><div class="co-in">{inner}</div></div>''')
    reps = max(1, int((b - a - 0.6) / 1.2))
    ov_js.append(f'''      tl.fromTo("#{cid} .co-in", {{scale:0.5, opacity:0, y:30}}, {{scale:1, opacity:1, y:0, duration:0.32, ease:"back.out(2.2)"}}, {a});
      tl.to("#{cid} .co-in", {{y:-10, duration:1.2, ease:"sine.inOut", yoyo:true, repeat:{reps}}}, {a+0.35:.2f});
      tl.to("#{cid} .co-in", {{opacity:0, scale:0.85, duration:0.18, ease:"power2.in"}}, {b-0.2:.2f});''')

# outro checklist
items = ''.join(f'<li id="ck{k}"><b>&#10003;</b><span>{k+1}. {esc(x)}</span></li>' for k, x in enumerate(checklist))
ov_html.append(f'''    <div id="recap" class="clip" data-start="{CL0:.2f}" data-duration="{141.3-CL0:.2f}"><div class="recap-in"><div class="rt">10 BENDA WAJIB TAHU</div><ul>{items}</ul></div></div>
    <div id="share" class="clip" data-start="{141.35}" data-duration="{END-0.1-141.35:.2f}"><div class="share-in"><div class="sbtn">&#10150; SHARE</div><div class="ssub">dekat kawan yang nak mai Korea</div></div></div>
    <div id="endcard" class="clip" data-start="{END:.2f}" data-duration="{DUR-END:.2f}"><div class="end-in"><div class="e1">Jumpa lagi!</div><div class="e2">ASSALAMUALAIKUM</div><div class="e3">KOREA &#183; 10 TIPS</div></div></div>''')
ov_js.append(f'''      tl.fromTo("#recap .recap-in", {{y:60, opacity:0}}, {{y:0, opacity:1, duration:0.4, ease:"power3.out"}}, {CL0:.2f});
      tl.to("#recap .recap-in", {{y:-12, duration:1.4, ease:"sine.inOut", yoyo:true, repeat:4}}, {CL0+0.5:.2f});
      tl.to("#recap .recap-in", {{opacity:0, y:-40, duration:0.25, ease:"power2.in"}}, 141.0);
      tl.fromTo("#share .share-in", {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.4, ease:"back.out(2.4)"}}, 141.4);
      tl.to("#share .sbtn", {{scale:0.9, duration:0.1, ease:"power2.in", yoyo:true, repeat:1}}, {SHARE+0.3:.2f});
      tl.to("#share .share-in", {{y:-12, duration:1.1, ease:"sine.inOut", yoyo:true, repeat:2}}, 141.9);
      tl.fromTo("#endcard .end-in", {{y:70, opacity:0}}, {{y:0, opacity:1, duration:0.5, ease:"power3.out"}}, {END:.2f});
      tl.to("#endcard .end-in", {{y:-14, duration:1.3, ease:"sine.inOut", yoyo:true, repeat:1}}, {END+0.5:.2f});''')
for k in range(10):
    ov_js.append(f'''      tl.fromTo("#ck{k}", {{x:-60, opacity:0}}, {{x:0, opacity:1, duration:0.25, ease:"power3.out"}}, {CL0+0.12+k*0.24:.2f});''')

ov = f'''<template>
  <style>
    #root {{ position:absolute; inset:0; font-family:"Montserrat", sans-serif; color:#fff; }}
    #root .clip {{ position:absolute; left:0; width:100%; }}
    /* hook */
    #hook {{ top:330px; height:760px; }}
    .hook-in {{ display:flex; flex-direction:column; align-items:center; text-align:center; }}
    .h1 {{ font-weight:900; font-size:92px; letter-spacing:0.02em; text-shadow:0 8px 30px rgba(0,0,0,.6); }}
    .h2 {{ font-weight:900; font-size:236px; line-height:0.95; letter-spacing:0.04em; color:#ffd23f; text-shadow:0 14px 50px rgba(0,0,0,.55); }}
    .h3 span {{ display:inline-block; margin-top:22px; background:#e63946; color:#fff; font-weight:900; font-size:54px; padding:16px 30px; border-radius:16px; box-shadow:0 14px 40px rgba(230,57,70,.45); }}
    #pening {{ top:520px; height:500px; }}
    .pen-in {{ margin:0 auto; width:760px; text-align:center; font-weight:900; font-size:128px; line-height:0.98; color:#fff; background:#e63946; padding:30px 20px; border-radius:26px; box-shadow:0 20px 60px rgba(0,0,0,.5); transform:rotate(-6deg); }}
    #intro {{ top:340px; height:740px; }}
    .intro-in {{ display:flex; flex-direction:column; align-items:center; }}
    .pill {{ font-weight:800; font-size:38px; letter-spacing:.12em; padding:14px 30px; border-radius:999px; background:rgba(255,255,255,.14); border:2px solid rgba(255,255,255,.55); }}
    .big10 {{ font-weight:900; font-size:340px; line-height:1; color:#ffd23f; text-shadow:0 20px 60px rgba(0,0,0,.55); margin-top:10px; }}
    .big10 span {{ display:inline-block; }}
    .i2 {{ font-weight:900; font-size:76px; letter-spacing:.03em; text-shadow:0 8px 30px rgba(0,0,0,.6); }}
    /* progress */
    #prog {{ top:236px; height:20px; }}
    .prog-in {{ display:flex; gap:10px; justify-content:center; }}
    .prog-in i {{ position:relative; width:70px; height:8px; border-radius:6px; background:rgba(255,255,255,.28); overflow:hidden; }}
    .prog-in i b {{ position:absolute; inset:0; background:#ffd23f; transform-origin:0 50%; transform:scaleX(0); }}
    /* tip card */
    .tip {{ top:300px; height:420px; }}
    .tip-in {{ display:flex; flex-direction:column; align-items:center; text-align:center; }}
    .tnum {{ display:flex; align-items:flex-end; gap:14px; }}
    .tnum .tl {{ font-weight:900; font-size:46px; letter-spacing:.14em; color:#fff; background:#e63946; padding:8px 18px 6px; border-radius:12px; margin-bottom:28px; }}
    .tnum .tn {{ font-weight:900; font-size:190px; line-height:.9; color:#ffd23f; text-shadow:0 14px 40px rgba(0,0,0,.55); }}
    .ttitle {{ margin-top:14px; max-width:860px; font-weight:900; font-size:64px; line-height:1.08; text-shadow:0 6px 26px rgba(0,0,0,.75); }}
    /* callouts */
    .co {{ top:760px; height:300px; }}
    .co-in {{ display:flex; flex-wrap:wrap; justify-content:center; align-items:center; gap:14px; text-align:center; }}
    .co.big {{ top:700px; height:380px; }}
    .co.stack.s0 {{ top:730px; }} .co.stack.s1 {{ top:820px; }} .co.stack.s2 {{ top:910px; }} .co.stack.s3 {{ top:1000px; }}
    .co.stack {{ height:80px; }}
    .co.row {{ top:800px; height:100px; }}
    .co.row.r0 .co-in {{ justify-content:flex-start; padding-left:150px; }}
    .co.row.r1 .co-in {{ justify-content:center; }}
    .co.row.r2 .co-in {{ justify-content:flex-end; padding-right:150px; }}
    .chip {{ display:inline-flex; align-items:center; gap:14px; font-weight:800; font-size:46px; color:#14161c; background:#fff; padding:14px 28px; border-radius:999px; box-shadow:0 12px 34px rgba(0,0,0,.4); }}
    .chip.bad {{ background:#fff; color:#14161c; }}
    .chip .x {{ display:inline-flex; width:46px; height:46px; border-radius:50%; background:#e63946; color:#fff; font-size:30px; align-items:center; justify-content:center; }}
    .chip.naver {{ background:#03c75a; color:#fff; }}
    .chip .n {{ display:inline-flex; width:46px; height:46px; border-radius:10px; background:#fff; color:#03c75a; font-size:34px; font-weight:900; align-items:center; justify-content:center; }}
    .chip.pin .p {{ width:34px; height:34px; border-radius:50% 50% 50% 0; background:#e63946; transform:rotate(-45deg); }}
    .chip.ice {{ background:#dff3ff; color:#0b3954; }}
    .chip.store {{ background:#ffd23f; color:#14161c; font-weight:900; }}
    .chip.warn {{ background:#e63946; color:#fff; }}
    .sub {{ width:100%; font-weight:800; font-size:40px; text-shadow:0 4px 18px rgba(0,0,0,.8); }}
    .tcard {{ position:relative; width:520px; height:320px; border-radius:28px; background:linear-gradient(135deg,#ffd23f 0%,#ff9f1c 100%); box-shadow:0 26px 60px rgba(0,0,0,.5); display:flex; align-items:center; justify-content:center; gap:6px; }}
    .tcard .t1 {{ font-weight:900; font-size:150px; color:#e63946; }}
    .tcard .t2 {{ font-weight:900; font-size:92px; color:#14161c; }}
    .tcard .tchip {{ position:absolute; left:40px; top:40px; width:74px; height:56px; border-radius:10px; background:linear-gradient(135deg,#f6f1e1,#c9b98a); }}
    .stamp {{ width:330px; height:330px; border-radius:50%; border:16px solid #e63946; color:#e63946; background:rgba(255,255,255,.92); font-weight:900; font-size:96px; line-height:.95; display:flex; align-items:center; justify-content:center; text-align:center; transform:rotate(-12deg); box-shadow:0 20px 60px rgba(0,0,0,.45); }}
    .plug {{ width:240px; height:240px; border-radius:50%; background:#f2f2f2; box-shadow:inset 0 -10px 0 #cfcfcf, 0 20px 50px rgba(0,0,0,.45); display:flex; align-items:center; justify-content:center; gap:56px; }}
    .plug i {{ width:40px; height:40px; border-radius:50%; background:#2a2d34; }}
    .taxfree {{ width:420px; padding:28px 0; border-radius:26px; background:#0057b8; color:#fff; font-weight:900; font-size:110px; line-height:.95; text-align:center; border:8px solid #fff; box-shadow:0 22px 60px rgba(0,0,0,.45); }}
    .tr {{ display:flex; align-items:center; gap:22px; background:#fff; color:#14161c; padding:26px 36px; border-radius:30px; box-shadow:0 22px 60px rgba(0,0,0,.45); font-weight:900; font-size:58px; }}
    .tr b {{ color:#03c75a; font-size:64px; }}
    /* outro */
    #recap {{ top:300px; height:760px; }}
    .recap-in {{ margin:0 auto; width:840px; padding:34px 44px; border-radius:34px; background:rgba(10,12,18,.62); border:2px solid rgba(255,255,255,.18); box-shadow:0 30px 80px rgba(0,0,0,.45); }}
    .rt {{ font-weight:900; font-size:52px; color:#ffd23f; text-align:center; margin-bottom:16px; }}
    .recap-in ul {{ list-style:none; }}
    .recap-in li {{ display:flex; align-items:center; gap:18px; font-weight:800; font-size:40px; line-height:1.55; }}
    .recap-in li b {{ display:inline-flex; width:42px; height:42px; border-radius:50%; background:#03c75a; color:#fff; font-size:28px; align-items:center; justify-content:center; }}
    #share {{ top:620px; height:420px; }}
    .share-in {{ display:flex; flex-direction:column; align-items:center; gap:24px; }}
    .sbtn {{ font-weight:900; font-size:88px; color:#14161c; background:#ffd23f; padding:26px 64px; border-radius:999px; box-shadow:0 24px 60px rgba(255,210,63,.35), 0 20px 50px rgba(0,0,0,.4); }}
    .ssub {{ font-weight:800; font-size:44px; text-shadow:0 6px 24px rgba(0,0,0,.8); }}
    #endcard {{ top:560px; height:560px; }}
    .end-in {{ display:flex; flex-direction:column; align-items:center; text-align:center; }}
    .e1 {{ font-weight:900; font-size:150px; color:#ffd23f; text-shadow:0 18px 50px rgba(0,0,0,.55); }}
    .e2 {{ font-weight:900; font-size:72px; letter-spacing:.06em; text-shadow:0 8px 30px rgba(0,0,0,.7); }}
    .e3 {{ margin-top:26px; font-weight:800; font-size:36px; letter-spacing:.3em; padding:12px 28px; border-radius:999px; border:2px solid rgba(255,255,255,.6); }}
  </style>
  <div id="root" data-composition-id="overlays" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{chr(10).join(ov_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(ov_js)}
    window.__timelines["overlays"] = tl;
  </script>
</template>
'''

# ---------------- captions ----------------
cap_html = []; cap_js = []
gi = 0
for g in groups:
    a = max(0.15, g[0]['start'] - 0.05)
    b = g[-1]['end'] + 0.12
    nxt = groups[gi + 1][0]['start'] - 0.06 if gi + 1 < len(groups) else b
    b = min(b, nxt) if nxt > a + 0.2 else b
    b = max(b, a + 0.35)
    spans = ''.join(f'<span id="cw{gi}_{j}" class="w{" k" if w["key"] else ""}">{esc(w["text"])}</span> ' for j, w in enumerate(g))
    cap_html.append(f'''    <div id="cg{gi}" class="clip cg" data-start="{a:.3f}" data-duration="{b-a:.3f}"><div class="cg-in">{spans.strip()}</div></div>''')
    cap_js.append(f'''    tl.fromTo("#cg{gi} .cg-in", {{y:18, scale:0.92}}, {{y:0, scale:1, duration:0.14, ease:"back.out(2)"}}, {a:.3f});''')
    for j, w in enumerate(g):
        cap_js.append(f'''    tl.fromTo("#cw{gi}_{j}", {{opacity:0.0, scale:0.7}}, {{opacity:1, scale:1, duration:0.09, ease:"back.out(2.5)"}}, {max(a, w['start']-0.04):.3f});''')
    gi += 1
cap = f'''<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .cg {{ position:absolute; left:0; width:100%; top:1030px; height:218px; display:flex; align-items:flex-end; justify-content:center; overflow:visible; }}
    .cg-in {{ width:100%; padding:0 110px; text-align:center; font-family:"Montserrat", sans-serif; font-weight:900; font-size:68px; line-height:1.08; color:#fff;
      -webkit-text-stroke:2px rgba(0,0,0,.55); paint-order:stroke fill; text-shadow:0 6px 22px rgba(0,0,0,.75), 0 2px 4px rgba(0,0,0,.8); }}
    .w {{ display:inline-block; }}
    .w.k {{ color:#ffd23f; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(cap_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
'''
open(f'{PRJ}/index.html', 'w').write(root)
open(f'{PRJ}/compositions/overlays.html', 'w').write(ov)
open(f'{PRJ}/compositions/captions.html', 'w').write(cap)
print('tips', tip_starts)
print('shots', len(shots), 'sfx', len(sfx), 'callouts', len(callouts), 'captions', len(groups))
