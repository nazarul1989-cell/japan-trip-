import json,re
segs=json.load(open('vo_tight_words.json'))
S="""Wei hangpa! Kalau hangpa plan nak mai Korea, jangan dok seronok beli tiket flight saja!
Ada benda yang hangpa kena tahu dulu.
Kalau tak, sampai Korea nanti boleh pening kepala!
Assalamualaikum! Hari ni aku nak share 10 benda penting sebelum hangpa mai Korea!
Nombor 1. Google Maps tak berapa nak boleh pakai!
Jangan dok bergantung sangat dekat Google Maps.
Mai Korea ni hangpa kena download Naver Map.
Baru senang nak cari tempat, restoran dengan stesen train.
Nombor 2.
Kena ada kad T-money!
Kad ni memang penting.
Nak naik subway, bas semua boleh guna.
Beli siap-siap dekat convenience store. Tak payah dok beli tiket setiap kali nak naik train.
Nombor 3.
Makanan halal kena rancang!
Jangan tunggu sampai perut lapar baru nak cari makanan halal.
Kawasan Itaewon ada banyak pilihan.
Simpan siap-siap lokasi restoran halal.
Nombor 4.
Musim sejuk bukan sejuk biasa!
Kalau mai bulan Disember sampai Februari,
jangan dok pakai jaket nipis. Boleh menggigil hangpa!
Bawa thermal, glove, scarf dengan kasut yang sesuai.
Nombor 5.
Convenience store memang merata!
CU, GS25 dengan 7-Eleven ni memang banyak.
Lapar tengah malam pun boleh cari makanan.
Tapi ingat, bukan semua makanan tu halal.
Nombor 6.
Tak perlu bagi tip!
Budaya tipping dekat Korea ni bukan macam negara lain.
Makan dekat restoran, bayar ikut harga dalam bil saja.
Tak payah dok tambah tip.
Nombor 7.
Jangan lupa travel adapter!
Korea guna plug dua pin bulat.
Kalau tak bawa adapter,
sampai hotel nanti telefon tak boleh cas.
Haa, masa tu baru nak menyesal!
Nombor 8.
Shopping boleh dapat Tax Refund!
Kalau hangpa shopping skincare, baju atau barang lain,
cari kedai yang ada tanda Tax Free.
Simpan resit dan ikut prosedur refund.
Boleh jimat duit shopping!
Nombor 9.
Jangan terlepas train terakhir!
Subway Korea bukan 24 jam tau!
Kalau dok shopping sampai tengah malam,
semak waktu train terakhir.
Jangan sampai kena naik teksi, mahal pula!
Nombor 10.
Download Papago!
Kalau tak reti bahasa Korea, jangan risau.
Download Papago.
Nak translate menu, tanya arah atau berkomunikasi dengan orang Korea pun senang.
Haa, macam mana hangpa?
Ini 10 benda yang aku rasa wajib tahu sebelum mai Korea.
Jangan mai bercuti sampai stres.
Kita mai nak enjoy, bukan nak pening kepala!
Kalau rasa video ni bermanfaat,
share dekat kawan-kawan yang plan nak mai Korea.
Jumpa lagi, Assalamualaikum!""".split("\n")
assert len(S)==len(segs),(len(S),len(segs))
KEY={'korea','naver','map','t-money','halal','itaewon','disember','februari','thermal','glove','scarf','cu,','gs25','7-eleven','tip!','tip.','tipping','adapter!','adapter,','plug','tax','refund!','free.','refund.','terakhir!','terakhir.','24','teksi,','papago!','papago.','10','pening','enjoy,','stres.','share','assalamualaikum!','wei','jimat','percuma','subway,','bas','dua','pin','bulat.','menggigil','mahal'}
words=[]
for seg,text in zip(segs,S):
    toks=text.split()
    if text.startswith('Nombor'): continue  # number title card handles these
    ww=seg['w']
    if len(ww)==len(toks):
        times=[(w[0],w[1]) for w in ww]
    else:
        a,b=seg['s'],seg['e']
        tot=sum(len(t)+1 for t in toks); acc=0; times=[]
        for t in toks:
            s=a+(b-a)*acc/tot; acc+=len(t)+1; times.append((s,a+(b-a)*acc/tot))
    for t,(s,e) in zip(toks,times):
        words.append({"text":t,"start":round(s,3),"end":round(e,3),"key":t.lower().strip('!?.,') in {k.strip('!?.,') for k in KEY}})
# groups: max 3 words, break on punctuation or gap>=0.15
groups=[];cur=[]
for i,w in enumerate(words):
    cur.append(w)
    nxt=words[i+1] if i+1<len(words) else None
    brk = len(cur)>=3 or w['text'][-1] in '.,!?' or nxt is None or nxt['start']-w['end']>=0.15
    if len(cur)==1 and nxt and nxt['text'] in ('dok','ni','tu') : brk=False
    if brk: groups.append(cur); cur=[]
json.dump(groups,open('caption_groups.json','w'),ensure_ascii=False)
print(len(words),'words',len(groups),'groups')
