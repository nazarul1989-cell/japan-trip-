import json, re, subprocess, html, os

W = '/tmp/claude-0/s/057852600911/scratchpad/work/'
P = '/tmp/claude-0/s/057852600911/scratchpad/hf/sneakers/'
T = json.load(open(W + 'timing.json'))
SH = json.load(open(W + 'shots.json'))
shots, END = SH['shots'], round(SH['end'], 3)
sent = T['sent']
words = T['words']
SW = {}
for w in words:
    SW.setdefault(w['si'], []).append(w)


def wt(si, key):
    """start time of word in sentence si; key = index or substring"""
    ws = SW[si]
    if isinstance(key, int):
        return ws[key]['s']
    for w in ws:
        if key.lower() in w['t'].lower():
            return w['s']
    raise KeyError((si, key))


def S(si):
    return sent[si]['s']


r = lambda x: round(x, 3)
els, js, sfx = [], [], []
uid = [0]


def nid(p):
    uid[0] += 1
    return f"{p}{uid[0]}"


def layer(inner, start, dur, z=10, cls=''):
    i = nid('L')
    els.append(f'<div id="{i}" class="clip layer {cls}" data-start="{r(start)}" data-duration="{r(dur)}" style="z-index:{z}">{inner}</div>')
    return i


# ---------------- shots ----------------
TIP_SENT = {5: 1, 9: 2, 13: 3, 16: 4, 19: 5}
tip_starts = [S(k) for k in TIP_SENT]
for k, s in enumerate(shots):
    i = f"v{k:02d}"
    els.append(f'<video id="{i}" class="clip shot" muted playsinline src="assets/shots/s{k:02d}.mp4" '
               f'data-start="{r(s["start"])}" data-duration="{r(s["dur"] + 0.04)}" data-track-index="0" style="z-index:1"></video>')
    a, b = (1.0, 1.09) if k % 2 == 0 else (1.09, 1.0)
    js.append(f'tl.fromTo("#{i}",{{scale:{a}}},{{scale:{b},duration:{r(s["dur"])},ease:"none"}},{r(s["start"])});')
    # punch-in on tip / section starts
    if any(abs(s['start'] - (t - 0.06)) < 0.05 for t in tip_starts) or k in (0,):
        js.append(f'tl.fromTo("#{i}",{{filter:"blur(14px) brightness(1.6)"}},{{filter:"blur(0px) brightness(1)",duration:0.28,ease:"power3.out"}},{r(s["start"])});')

# flash overlay
fl = layer('<div class="flash" id="flash"></div>', 0, END, z=50)
js.append('tl.set("#flash",{opacity:0},0);')
for t in [0.0] + [x - 0.06 for x in tip_starts] + [S(22) - 0.06]:
    js.append(f'tl.fromTo("#flash",{{opacity:0.85}},{{opacity:0,duration:0.22,ease:"power2.out",immediateRender:false}},{r(max(0, t))});')

# progress bar
layer('<div class="prog" data-layout-allow-safe-zone><div id="progfill"></div></div>', 0, END, z=40)
js.append(f'tl.fromTo("#progfill",{{scaleX:0}},{{scaleX:1,duration:{END},ease:"none"}},0);')

# ---------------- HOOK ----------------
hook_end = S(1) - 0.12
t5, tsh, tjp = wt(0, 0), wt(0, 2), wt(0, 5)
layer(f'''<div class="shade"></div><div class="hook" id="hook">
  <div class="hook-tag" id="hooktag">SEBELUM BELI KASUT KAT JEPUN&hellip;</div>
  <div class="hook-5" id="hook5">5 TIPS</div>
  <div class="hook-l2" id="hookl2">SHOPPING SNEAKERS</div>
  <div class="hook-l3" id="hookl3"><span class="flag"><i></i></span>DI JEPUN</div>
</div>''', 0, hook_end + 0.02, z=30)
js += [
    f'tl.fromTo("#hooktag",{{y:-40,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"back.out(2)"}},0.05);',
    f'tl.fromTo("#hook5",{{scale:2.6,opacity:0,filter:"blur(20px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:0.32,ease:"expo.out"}},{r(t5)});',
    f'tl.fromTo("#hookl2",{{x:-700,skewX:-20}},{{x:0,skewX:0,duration:0.3,ease:"power4.out"}},{r(tsh - 0.05)});',
    f'tl.fromTo("#hookl3",{{x:700,skewX:20}},{{x:0,skewX:0,duration:0.3,ease:"power4.out"}},{r(tjp - 0.12)});',
    # floating
    f'tl.to("#hook",{{y:-18,rotation:-1.2,duration:0.7,ease:"sine.inOut",repeat:3,yoyo:true}},0.3);',
    f'tl.to("#hook",{{scale:0.6,opacity:0,filter:"blur(12px)",duration:0.22,ease:"power3.in"}},{r(hook_end - 0.22)});',
]
sfx += [('impact', t5, -6), ('whoosh', tsh - 0.18, -4), ('pop', tjp - 0.08, -10), ('whoosh', hook_end - 0.3, -8)]

# ---------------- intro lower third ----------------
lt0 = S(1) + 0.1
layer('''<div class="lower" id="lower"><div class="pin"></div><div><b>SPACE DOLLAH</b><span>JAPAN TRIP &middot; TIPS SNEAKERS</span></div></div>''', lt0, S(3) - lt0, z=20)
js += [f'tl.fromTo("#lower",{{x:-600}},{{x:0,duration:0.4,ease:"power4.out"}},{r(lt0)});',
       f'tl.to("#lower",{{y:-8,duration:1.1,ease:"sine.inOut",repeat:3,yoyo:true}},{r(lt0 + 0.4)});',
       f'tl.to("#lower",{{x:-700,duration:0.3,ease:"power3.in"}},{r(S(3) - 0.32)});']
sfx.append(('pop', lt0, -12))

# ---------------- tip cards (center slam -> floating top pill) ----------------
TIPS = {5: ("SERBU", "ABC-MART"), 9: ("JANGAN LUPA", "ONITSUKA TIGER"), 13: ("CARI", "NEW BALANCE JEPUN"),
        16: ("PI SURVEY", "OUTLET"), 19: ("JANGAN LUPA", "TAX-FREE")}
keys = list(TIPS)
for n, si in enumerate(keys, 1):
    st = S(si) - 0.08
    en = (S(keys[n]) if n < len(keys) else S(22)) - 0.1
    a, b = TIPS[si]
    cid, pid = f"tc{n}", f"tp{n}"
    dots = ''.join(f'<i class="{"on" if d <= n else ""}"></i>' for d in range(1, 6))
    layer(f'''<div class="tipcard" id="{cid}"><div class="tipno">TIP #{n}</div><div class="tipa">{a}</div><div class="tipb">{b}</div></div>''',
          st, 1.75, z=32)
    layer(f'''<div class="tippill" id="{pid}"><span class="pn">{n}</span><span>{a} {b}</span></div><div class="dots">{dots}</div>''',
          st + 1.6, en - (st + 1.6), z=31)
    js += [
        f'tl.fromTo("#{cid}",{{scale:0.3,opacity:0,rotation:-6}},{{scale:1,opacity:1,rotation:0,duration:0.38,ease:"back.out(2.2)"}},{r(st)});',
        f'tl.to("#{cid}",{{y:-10,duration:0.5,ease:"sine.inOut",repeat:1,yoyo:true}},{r(st + 0.4)});',
        f'tl.to("#{cid}",{{y:-520,scale:0.35,opacity:0,duration:0.32,ease:"power3.in"}},{r(st + 1.42)});',
        f'tl.fromTo("#{pid}",{{y:-60,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:"back.out(2)"}},{r(st + 1.6)});',
        f'tl.to("#{pid}",{{y:-12,rotation:0.8,duration:1.3,ease:"sine.inOut",repeat:{max(1, int((en - st - 1.9) / 1.3))},yoyo:true}},{r(st + 1.9)});',
    ]
    sfx += [('riser', st - 0.85, -16), ('whoosh', st - 0.12, -3), ('impact', st + 0.02, -10), ('pop', st + 1.6, -14)]

# ---------------- stickers ----------------
def sticker(html_, t0, t1, z=28, anim='pop', sound=('pop', -9)):
    i = nid('st')
    m = re.search(r' style="([^"]*)"', html_)
    pos = m.group(1) if m else ''
    html_ = html_.replace(m.group(0), '') if m else html_
    layer(f'<div class="stk-wrap" id="{i}" style="{pos}">{html_}</div>', t0, t1 - t0, z=z)
    if anim == 'pop':
        js.append(f'tl.fromTo("#{i}",{{scale:0,rotation:-12}},{{scale:1,rotation:0,duration:0.3,ease:"back.out(3)"}},{r(t0)});')
    elif anim == 'stamp':
        js.append(f'tl.fromTo("#{i}",{{scale:3,opacity:0,rotation:-25}},{{scale:1,opacity:1,rotation:-8,duration:0.2,ease:"power4.in"}},{r(t0)});')
    js.append(f'tl.to("#{i}",{{y:-10,duration:0.9,ease:"sine.inOut",repeat:{max(1, int((t1 - t0 - 0.3) / 0.9))},yoyo:true}},{r(t0 + 0.3)});')
    js.append(f'tl.to("#{i}",{{scale:0,opacity:0,duration:0.16,ease:"power2.in"}},{r(t1 - 0.16)});')
    if sound:
        sfx.append((sound[0], t0, sound[1]))


e7 = S(8) - 0.1
sticker('<div class="chip c1" style="top:540px;left:140px">NIKE</div>', wt(7, 0), e7)
sticker('<div class="chip c2" style="top:650px;left:440px">ADIDAS</div>', wt(7, 1), e7)
sticker('<div class="chip c3" style="top:760px;left:180px">NEW BALANCE</div>', wt(7, 2), e7)
sticker('<div class="chip c4" style="top:870px;left:250px">MACAM-MACAM ADA!</div>', wt(7, 'macam'), e7, sound=('pop', -12))
sticker('<div class="tag" style="top:640px;left:150px">&yen; BANDING HARGA DULU!</div>', wt(12, 'banding'), S(13) - 0.12, sound=('cash', -8))
sticker('<div class="stamp" style="top:560px;left:250px">MADE IN<br>JAPAN</div>', wt(14, 'Made'), S(15) - 0.1, anim='stamp', sound=('stamp', -4))
sticker('<div class="loc" style="top:600px;left:125px"><span class="pin"></span>GOTEMBA PREMIUM OUTLETS</div>', wt(17, 'Gotemba') - 0.05, S(18) - 0.1)
sticker('<div class="loc" style="top:730px;left:180px"><span class="pin"></span>MITSUI OUTLET PARK</div>', wt(17, 'Mitsui') - 0.05, S(18) - 0.1)
sticker('<div class="sale" style="top:540px;left:310px">SALE<small>%</small></div>', wt(18, 'sale') - 0.25, S(19) - 0.1, sound=('cash', -7))
sticker('<div class="chk" style="top:640px;left:190px"><span class="tick"></span>BAWA PASSPORT</div>', wt(20, 'passport') - 0.1, S(21) - 0.1, sound=('tick', -6))
e24 = S(25) - 0.1
sticker('<div class="chk" style="top:560px;left:190px"><span class="tick"></span>PAKAI DULU</div>', wt(24, 'pakai'), e24, sound=('tick', -6))
sticker('<div class="chk" style="top:670px;left:190px"><span class="tick"></span>JALAN SIKIT</div>', wt(24, 'jalan'), e24, sound=('tick', -6))
sticker('<div class="chk" style="top:780px;left:190px"><span class="tick"></span>SELESA KA DAK?</div>', wt(24, 'tengok'), e24, sound=('tick', -6))
sticker('<div class="tag red" style="top:620px;left:220px">KAKI MERANA!</div>', wt(25, 'kaki'), S(26) - 0.1, anim='stamp', sound=('impact', -11))

# pesanan banner
pb0 = S(22) - 0.05
layer('<div class="banner" id="pes">PESANAN SPACE DOLLAH</div>', pb0, S(26) - 0.1 - pb0, z=31)
js += [f'tl.fromTo("#pes",{{scale:0,rotation:-8}},{{scale:1,rotation:-2,duration:0.35,ease:"back.out(2.5)"}},{r(pb0)});',
       f'tl.to("#pes",{{y:-14,rotation:1.5,duration:1.2,ease:"sine.inOut",repeat:{int((S(26) - pb0 - 0.5) / 1.2)},yoyo:true}},{r(pb0 + 0.35)});']
sfx += [('whoosh', pb0 - 0.15, -5), ('ding', pb0 + 0.05, -10)]

# ---------------- outro ----------------
o0 = S(27) - 0.05
layer('<div class="outro" id="outro"><div class="o1">SELAMAT</div><div class="o2">SHOPPING!</div></div>', o0, END - o0, z=33)
js += [f'tl.fromTo("#outro",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{r(o0)});',
       f'tl.to("#outro",{{y:-16,rotation:-1,duration:1.0,ease:"sine.inOut",repeat:4,yoyo:true}},{r(o0 + 0.4)});']
f0 = T['total'] - 0.35
layer('<div class="follow" id="follow"><b>FOLLOW</b> SPACE DOLLAH<span>untuk tips Jepun seterusnya</span></div>', f0, END - f0, z=34)
js.append(f'tl.to("#outro",{{opacity:0,scale:0.8,duration:0.2}},{r(f0 - 0.05)});')
js.append(f'tl.fromTo("#follow",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"back.out(2)"}},{r(f0)});')
sfx += [('whoosh', o0 - 0.15, -5), ('ding', f0, -8)]

# ---------------- captions ----------------
NOCAP = {0, 27}
caps = []
for si in range(len(sent)):
    if si in NOCAP:
        continue
    ws = SW[si]
    chunk = []
    for k, w in enumerate(ws):
        chunk.append(w)
        txt = ' '.join(x['t'] for x in chunk)
        brk = re.search(r'[,.!?:]$', w['t']) or len(chunk) >= 3 or len(txt) >= 15
        if brk or k == len(ws) - 1:
            if len(chunk) == 1 and caps and caps[-1][0]['si'] == si and len(caps[-1]) <= 3 and not re.search(r'[.!?:]$', caps[-1][-1]['t']):
                caps[-1] += chunk
            else:
                caps.append(chunk)
            chunk = []
for ci, ch in enumerate(caps):
    st = ch[0]['s'] - 0.04
    nxt = caps[ci + 1][0]['s'] - 0.04 if ci + 1 < len(caps) else ch[-1]['e'] + 0.4
    en = min(nxt, ch[-1]['e'] + 0.6)
    cid = f"cap{ci}"
    spans = ' '.join(f'<span id="{cid}w{j}">{html.escape(re.sub(r"[.:]$", "", w["t"]).upper())}</span>' for j, w in enumerate(ch))
    layer(f'<div class="cap" id="{cid}">{spans}</div>', st, en - st, z=25)
    js.append(f'tl.fromTo("#{cid}",{{y:24,scale:0.86,opacity:0}},{{y:0,scale:1,opacity:1,duration:0.14,ease:"back.out(2)"}},{r(st)});')
    for j, w in enumerate(ch):
        js.append(f'tl.fromTo("#{cid}w{j}",{{color:"#ffffff",scale:1}},{{color:"#FFD60A",scale:1.1,duration:0.06}},{r(w["s"])});')
        if j < len(ch) - 1:
            js.append(f'tl.to("#{cid}w{j}",{{color:"#ffffff",scale:1,duration:0.06}},{r(ch[j + 1]["s"])});')

# ---------------- audio element ----------------
els.append(f'<audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="{END}" data-track-index="9"></audio>')

CSS = open(W + 'style.css').read()
doc = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920" data-fps="30">
{chr(10).join(els)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>'''
open(P + 'index.html', 'w').write(doc)
json.dump(sorted(sfx, key=lambda x: x[1]), open(W + 'sfx_events.json', 'w'))
print('elements', len(els), 'tweens', len(js), 'sfx', len(sfx), 'captions', len(caps), 'END', END)
