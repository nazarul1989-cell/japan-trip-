import json, re, difflib
W=json.load(open('../vo/take2_words.json'))
cut=json.load(open('cutmap.json'))
# merge hyphen tokens
ws=[]
for w in W:
    if w['w'].startswith('-') and ws: ws[-1]['w']+=w['w']; ws[-1]['e']=w['e']
    else: ws.append(dict(w))
def m(t):
    best=None
    for s,e,d in cut:
        if s-1e-6<=t<=e+1e-6: return t-s+d
    # in removed gap -> snap to closest boundary
    cands=[]
    for s,e,d in cut: cands+= [(abs(t-s),d),(abs(t-e),d+e-s)]
    return min(cands)[1]
for w in ws: w['s']=round(m(w['s']),3); w['e']=round(m(w['e']),3)
ws.sort(key=lambda w:w['s'])
NUM={'5':'lima','2':'dua','3':'tiga','4':'empat','1':'satu'}
def norm(x):
    x=re.sub(r'[^a-z0-9]','',x.lower()); return NUM.get(x,x)
S=[
"5 TIPS SHOPPING SNEAKERS DI JEPUN",
"Assalamualaikum!",
"Haa, hari ni kita nak sembang sikit pasai shopping sneakers di Jepun.",
"Kepada hangpa yang mai Jepun ni, jangan dok sibuk beli souvenir saja.",
"Kasut pun kena pi survey sekali!",
"Satu. Serbu ABC-MART dulu!",
"Haa, kedai ni memang banyak pilihan.",
"Nike, Adidas, New Balance, macam-macam ada.",
"Kadang-kadang jumpa model yang takdak dekat Malaysia.",
"Dua. Jangan lupa Onitsuka Tiger!",
"Mai Jepun takkan tak tengok Onitsuka Tiger.",
"Banyak pilihan warna dan design menarik.",
"Tapi jangan terus beli, banding harga dulu naa!",
"Tiga. Cari New Balance keluaran Jepun.",
"Kalau hangpa peminat New Balance, cuba cari koleksi Made in Japan.",
"Ada model premium yang memang menarik untuk kaki sneakers.",
"Empat. Pi survey outlet!",
"Kalau nak cari kasut harga diskaun, boleh singgah Gotemba Premium Outlets atau Mitsui Outlet Park.",
"Mana tau ada kasut idaman tengah sale!",
"Lima. Jangan lupa tanya Tax-Free!",
"Bawa passport masa shopping.",
"Kedai yang menyertai skim Tax-Free mungkin boleh bagi pengecualian cukai kepada pelancong yang layak.",
"Pesanan Space Dollah:",
"Jangan beli kasut sebab nampak lawa saja.",
"Cuba pakai dulu, jalan sikit, tengok selesa ka dak.",
"Jangan sampai balik Malaysia kasut lawa, kaki pulak merana! Hahaha.",
"Jadi, kalau hangpa mai Jepun nanti, jangan lupa masukkan shopping sneakers dalam itinerary.",
"Selamat shopping, jangan sampai luggage tak muat sudah!",
]
toks=[]
for si,s in enumerate(S):
    for t in s.split(): toks.append({'t':t,'si':si})
A=[norm(t['t']) for t in toks]; B=[norm(w['w']) for w in ws]
sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag=='equal':
        for k in range(i2-i1): toks[i1+k]['s']=ws[j1+k]['s']; toks[i1+k]['e']=ws[j1+k]['e']
    elif tag=='replace':
        s0=ws[j1]['s']; e0=ws[j2-1]['e']; n=i2-i1
        for k in range(n): toks[i1+k]['s']=s0+(e0-s0)*k/n; toks[i1+k]['e']=s0+(e0-s0)*(k+1)/n
# fill inserts by interpolation
for i,t in enumerate(toks):
    if 's' not in t:
        j=i
        while j<len(toks) and 's' not in toks[j]: j+=1
        prev_e=toks[i-1]['e'] if i>0 else 0
        nxt_s=toks[j]['s'] if j<len(toks) else prev_e+1
        n=j-i
        for k in range(n):
            toks[i+k]['s']=prev_e+(nxt_s-prev_e)*k/n; toks[i+k]['e']=prev_e+(nxt_s-prev_e)*(k+1)/n
# sentences
sent=[]
for si,s in enumerate(S):
    tt=[t for t in toks if t['si']==si]
    sent.append({'i':si,'text':s,'s':round(tt[0]['s'],3),'e':round(tt[-1]['e'],3)})
TOTAL=round(cut[-1][2]+cut[-1][1]-cut[-1][0],3)
json.dump({'words':[{k:(round(v,3) if isinstance(v,float) else v) for k,v in t.items()} for t in toks],'sent':sent,'total':TOTAL},open('timing.json','w'),ensure_ascii=False,indent=0)
for s in sent: print(f"{s['i']:2d} {s['s']:6.2f}-{s['e']:6.2f} {s['text'][:60]}")
print('TOTAL',TOTAL)
