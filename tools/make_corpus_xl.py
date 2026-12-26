#!/usr/bin/env python3
# make_corpus_xl.py -- the big corpus: data/polyglot_xl.knl.  10 cities, ~12 date phrases per language (each one is checked against the real
# date scanner, `knlpai extract`, and dropped when it does not parse), politeness wrappers, bare answers, a large out-of-scope share.
# Usage: python3 make_corpus_xl.py polyglot.knl polyglot_xl.knl [knlpai-binary] [book_per_language]
import sys, random, subprocess
import make_corpus as M
random.seed(11)
base,out=sys.argv[1],sys.argv[2]; BIN=sys.argv[3] if len(sys.argv)>3 else "knlpai"; NB=int(sys.argv[4]) if len(sys.argv)>4 else 900
L=M.LANGS
NEW={ # extra cities: per language name
"Dubai":    dict(en="Dubai",es="Dubái",de="Dubai",hi="दुबई",zh="迪拜",ja="ドバイ",ar="دبي",ru="Дубай"),
"Singapore":dict(en="Singapore",es="Singapur",de="Singapur",hi="सिंगापुर",zh="新加坡",ja="シンガポール",ar="سنغافورة",ru="Сингапур"),
"Madrid":   dict(en="Madrid",es="Madrid",de="Madrid",hi="मैड्रिड",zh="马德里",ja="マドリード",ar="مدريد",ru=("Мадрида","Мадрид")),
"Berlin":   dict(en="Berlin",es="Berlín",de="Berlin",hi="बर्लिन",zh="柏林",ja="ベルリン",ar="برلين",ru=("Берлина","Берлин")),
}
M.C.update(NEW)
MORE={
"en":[("saturday","on ",""),("sunday","on ",""),("next friday","",""),("march 20","on ",""),("2nd of april","on ","")],
"es":[("sábado","el ",""),("domingo","el ",""),("el próximo viernes","",""),("el 20 de marzo","",""),("el 2 de abril","","")],
"de":[("Samstag","am ",""),("Sonntag","am ",""),("nächsten Freitag","",""),("20. März","am ",""),("2. April","am ","")],
"hi":[("शनिवार",""," को"),("रविवार",""," को"),("अगले शुक्रवार","",""),("20 मार्च",""," को"),("2 अप्रैल",""," को")],
"zh":[("星期六","",""),("星期日","",""),("下周五","",""),("3月20日","",""),("4月2日","","")],
"ja":[("土曜日","","に"),("日曜日","","に"),("来週の金曜日","","に"),("3月20日","","に"),("4月2日","","に")],
"ar":[("السبت","يوم ",""),("الأحد","يوم ",""),("الجمعة القادمة","يوم ",""),("20 مارس","في ",""),("2 أبريل","في ","")],
"ru":[("субботу","в ",""),("воскресенье","в ",""),("следующую пятницу","на ",""),("20 марта","на ",""),("2 апреля","на ","")],
}
def parses(l,t,pre,post):
    o=subprocess.run([BIN,"extract",pre+t+post,"--today","2026-12-13","--lang",l],capture_output=True,text=True).stdout
    return any(x.startswith("date\t") and x.split("\t")[2].strip("'")==t for x in o.splitlines()) or any(x.startswith("date\t") and t in x.split("\t")[2] for x in o.splitlines())
for l in L:
    ok=[]
    for d in M.D[l]+MORE[l]:
        if parses(l,*d): ok.append(d)
        else: print("dropped date phrase:",l,d)
    M.D[l]=ok
WRAP={
"en":[("",""),("please ",""),("",", please"),("hey, ",""),("could you ","")],
"es":[("",""),("por favor, ",""),("",", por favor"),("oye, ","")],
"de":[("",""),("bitte ",""),("",", bitte"),("hallo, ","")],
"hi":[("",""),("कृपया ",""),("",", जल्दी"),("सुनो, ","")],
"zh":[("",""),("请",""),("","，谢谢"),("你好，",""),("","吧")],
"ja":[("",""),("","お願いします"),("すみません、",""),("","、急ぎで")],
"ar":[("",""),("من فضلك ",""),("",", من فضلك"),("مرحبا، ","")],
"ru":[("",""),("пожалуйста, ",""),("",", пожалуйста"),("слушай, ","")],
}
def wrap(l,s,pre,post):
    return pre+s+post
cities=list(M.C)
ex={k:[] for k in ["book_flight","check_status","out_of_scope","greet","thanks"]}
seen=set()
def add(k,s):
    if s.lower() in seen: return False
    seen.add(s.lower()); ex[k].append(s); return True
for l in L:
    dates=M.D[l]
    n=0; tries=0
    while n<NB and tries<NB*60:
        tries+=1
        fr=random.choice(M.BOOK[l]); F,T=random.sample(cities,2); dt=random.choice(dates)
        w=random.choice(WRAP[l]); s=wrap(l,M.book(l,fr,F,T,dt),*w)
        if add("book_flight",s): n+=1
    for fr in M.PARTIAL[l]:
        for _ in range(12):
            F,T=random.sample(cities,2); add("book_flight",wrap(l,M.book(l,fr,F,T,random.choice(dates)),*random.choice(WRAP[l])))
    for k in cities:
        add("book_flight",f"[{M.city(k,l,'to')}](to)")
    for dt in dates: add("book_flight",M.datefill(l,dt))
    n=0; tries=0
    while n<NB//3 and tries<NB*20:
        tries+=1
        s=wrap(l,random.choice(M.STATUS[l]).replace("{N}","[%s](flight_no)"%M.fnum()),*random.choice(WRAP[l]))
        if add("check_status",s): n+=1
    for _ in range(10): add("check_status","[%s](flight_no)"%M.fnum())
    for lst,key in ((M.GREET,"greet"),(M.THANKS,"thanks")):
        items=lst[l]
        for s in items:
            for suf in ("","!"," ！" if l in("zh","ja") else "!!"):
                add(key,s+suf); add(key,s[:1].upper()+s[1:]+suf)
        for _ in range(110):
            a,b=random.sample(items,2); add(key,a+", "+b)
    oos=M.OOS[l]+M.OOS_X[l]
    for s in oos:
        for w in WRAP[l]: add("out_of_scope",wrap(l,s,*w)); add("out_of_scope",wrap(l,s,*w)+"?")
    for fr in M.OOS_CITY[l]:
        for k in cities:
            for w in WRAP[l]: add("out_of_scope",wrap(l,fr.replace("{C}",M.city(k,l,"to")),*w))
# keep the hand-written domain, with the four new cities in the gazetteer and the examples replaced
src=open(base,encoding="utf-8").read().split("\n"); res=[]; cur=None
for ln in src:
    if ln.startswith("entity city:"):
        ln=ln+" | "+" | ".join("%s = %s"%(k,", ".join(sorted({(v if isinstance(v,str) else v[0]) for v in [NEW[k][x] for x in L]}|{w for x in L if isinstance(NEW[k][x],tuple) for w in NEW[k][x]})))
                              for k in NEW)
    res.append(ln)
lines=res; curs=[]; c=None
for ln in lines:
    if ln.startswith("intent "): c=ln.split()[1]
    elif ln.startswith("act "): c=None
    curs.append(c)
outl=[]; i=0; n=len(lines)
while i<n:
    c=curs[i]
    if lines[i].startswith("  example:"): i+=1; continue
    outl.append(lines[i])
    if lines[i].startswith("intent ") and c in ex:
        j=i+1
        while j<n and curs[j]==c and lines[j].strip()!="":
            if not lines[j].startswith("  example:"): outl.append(lines[j])
            j+=1
        random.shuffle(ex[c])
        for s in ex[c]: outl.append("  example: "+s)
        i=j; continue
    i+=1
tot=sum(len(v) for v in ex.values())
open(out,"w",encoding="utf-8").write("# polyglot_xl.knl -- GENERATED by make_corpus_xl.py from polyglot.knl: %d training examples in 8 languages, 10 cities.\n# knlpai train polyglot_xl.knl -o xl.knm   (a few minutes)\n"%tot+"\n".join(outl))
for k,v in ex.items(): print(k,len(v))
print("total",tot)
