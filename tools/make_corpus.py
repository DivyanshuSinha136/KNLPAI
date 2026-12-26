#!/usr/bin/env python3
# make_corpus.py -- generates data/polyglot_big.knl: the polyglot flight domain with a large generated training corpus
# (frames x cities x dates x flight numbers, 8 languages).  Deterministic (seeded).  Usage: python3 make_corpus.py polyglot.knl out.knl [per_frame]
import random, sys, subprocess, re
random.seed(7)
LANGS=["en","es","de","hi","zh","ja","ar","ru"]
C={ # city key -> per language (from-form, to-form)
"Delhi":   dict(en="Delhi",es="Delhi",de="Delhi",hi="दिल्ली",zh="德里",ja="デリー",ar="دلهي",ru="Дели"),
"Mumbai":  dict(en="Mumbai",es="Mumbai",de="Mumbai",hi="मुंबई",zh="孟买",ja="ムンバイ",ar="مومباي",ru="Мумбаи"),
"Paris":   dict(en="Paris",es="París",de="Paris",hi="पेरिस",zh="巴黎",ja="パリ",ar="باريس",ru=("Парижа","Париж")),
"London":  dict(en="London",es="Londres",de="London",hi="लंदन",zh="伦敦",ja="ロンドン",ar="لندن",ru=("Лондона","Лондон")),
"Tokyo":   dict(en="Tokyo",es="Tokio",de="Tokio",hi="टोक्यो",zh="东京",ja="東京",ar="طوكيو",ru="Токио"),
"Goa":     dict(en="Goa",es="Goa",de="Goa",hi="गोवा",zh="果阿",ja="ゴア",ar="غوا",ru="Гоа"),
}
def city(k,l,role):
    v=C[k][l]
    if isinstance(v,tuple): return v[0] if role=="from" else v[1]
    return v
# dates: (text, pre, post)
D={
"en":[("tomorrow","",""),("day after tomorrow","",""),("friday","on ",""),("next monday","",""),("5th of march","on ",""),("march 14","on ","")],
"es":[("mañana","",""),("pasado mañana","",""),("viernes","el ",""),("lunes","el ",""),("el 5 de marzo","",""),("el 14 de marzo","","")],
"de":[("morgen","",""),("übermorgen","",""),("Freitag","am ",""),("nächsten Montag","",""),("5. März","am ",""),("14. März","am ","")],
"hi":[("कल","",""),("परसों","",""),("शुक्रवार",""," को"),("अगले सोमवार","",""),("5 मार्च",""," को"),("14 मार्च",""," को")],
"zh":[("明天","",""),("后天","",""),("星期五","",""),("下周一","",""),("3月5日","",""),("3月14日","","")],
"ja":[("明日","",""),("明後日","",""),("金曜日","","に"),("来週の月曜日","","に"),("3月5日","","に"),("3月14日","","に")],
"ar":[("غدا","",""),("بعد غد","",""),("الجمعة","يوم ",""),("الاثنين القادم","يوم ",""),("5 مارس","في ",""),("14 مارس","في ","")],
"ru":[("завтра","",""),("послезавтра","",""),("пятницу","в ",""),("следующий понедельник","на ",""),("5 марта","на ",""),("14 марта","на ","")],
}
BOOK={
"en":["book a flight from {F} to {T} {DATE}","i need a ticket from {F} to {T} {DATE}","fly me to {T} from {F} {DATE}","i want to travel from {F} to {T} {DATE}","reserve a seat from {F} to {T} {DATE}","can you book me a flight to {T} from {F} {DATE}","get me a ticket from {F} to {T} {DATE} please","i would like to fly from {F} to {T} {DATE}","find a flight to {T} from {F} {DATE}","flight from {F} to {T} {DATE}"],
"es":["reserva un vuelo de {F} a {T} {DATE}","quiero un billete de {F} a {T} {DATE}","necesito volar a {T} desde {F} {DATE}","quiero viajar de {F} a {T} {DATE}","reserva un vuelo a {T} desde {F} {DATE}","¿puedes reservarme un vuelo de {F} a {T} {DATE}?","busca un vuelo de {F} a {T} {DATE}","me gustaría volar de {F} a {T} {DATE}","un billete a {T} desde {F} {DATE}, por favor","vuelo de {F} a {T} {DATE}"],
"de":["buche einen Flug von {F} nach {T} {DATE}","ich möchte von {F} nach {T} fliegen {DATE}","ich brauche ein Ticket nach {T} von {F} {DATE}","bitte einen Flug von {F} nach {T} {DATE}","ich will nach {T} von {F} fliegen {DATE}","kannst du mir einen Flug von {F} nach {T} buchen {DATE}","such einen Flug nach {T} von {F} {DATE}","ich würde gern von {F} nach {T} reisen {DATE}","ein Ticket von {F} nach {T} {DATE}","Flug von {F} nach {T} {DATE}"],
"hi":["{DATE} {F} से {T} की फ्लाइट बुक करो","मुझे {DATE} {F} से {T} जाना है","{DATE} {F} से {T} का टिकट चाहिए","{F} से {T} की फ्लाइट बुक करें {DATE}","{F} से {T} का टिकट बुक करो {DATE}","मुझे {T} जाना है {F} से {DATE}","क्या आप {F} से {T} की फ्लाइट बुक कर सकते हैं {DATE}","{F} से {T} की उड़ान खोजो {DATE}","{DATE} {T} के लिए टिकट बुक करो {F} से","{F} से {T} फ्लाइट {DATE}"],
"zh":["订一张{DATE}从{F}到{T}的机票","我想{DATE}从{F}飞{T}","帮我订{DATE}去{T}的机票，从{F}出发","预订{DATE}从{F}到{T}的航班","我要买{DATE}从{F}到{T}的机票","请帮我订{DATE}从{F}飞往{T}的航班","查一下{DATE}从{F}到{T}的航班","我需要{DATE}去{T}的机票，从{F}出发","{DATE}从{F}到{T}的机票","想订{DATE}{F}到{T}的飞机票"],
"ja":["{DATE}{F}から{T}までの航空券を予約して","{DATE}{F}から{T}へ飛びたい","{DATE}{T}行きのチケットが必要です、{F}から","{DATE}{F}から{T}へのフライトを予約したい","{DATE}{F}から{T}まで飛行機を取りたい","{F}から{T}までのフライトを{DATE}予約してください","{DATE}{F}発{T}行きの便を探して","{F}から{T}へ行きたい、{DATE}","{F}から{T}の航空券、{DATE}","{DATE}の{F}から{T}までのチケットをお願いします"],
"ar":["احجز رحلة من {F} إلى {T} {DATE}","أريد السفر من {F} إلى {T} {DATE}","أحتاج تذكرة إلى {T} من {F} {DATE}","احجز لي رحلة من {F} إلى {T} {DATE}","أريد تذكرة من {F} إلى {T} {DATE}","هل يمكنك حجز رحلة من {F} إلى {T} {DATE}","ابحث عن رحلة إلى {T} من {F} {DATE}","أود السفر إلى {T} من {F} {DATE}","تذكرة من {F} إلى {T} {DATE}","رحلة من {F} إلى {T} {DATE}"],
"ru":["забронируй билет из {F} в {T} на {DATE}","я хочу лететь из {F} в {T} {DATE}","мне нужен билет в {T} из {F} {DATE}","забронируйте рейс из {F} в {T} {DATE}","нужен билет из {F} в {T} {DATE}","можешь забронировать мне рейс из {F} в {T} {DATE}","найди рейс в {T} из {F} {DATE}","хочу полететь из {F} в {T} {DATE}","билет из {F} в {T}, {DATE}","рейс из {F} в {T} {DATE}"],
}
# the ru frames "на {DATE}" carry their own preposition: strip the date's pre for them
PARTIAL={ # only some slots: (frame, which)
"en":["i want to go to {T}","flight to {T} please","i need a flight {DATE}","book me a ticket from {F}"],
"es":["quiero ir a {T}","un vuelo a {T}, por favor","necesito un vuelo {DATE}","reserva un billete desde {F}"],
"de":["ich will nach {T}","bitte einen Flug nach {T}","ich brauche einen Flug {DATE}","buche ein Ticket ab {F}"],
"hi":["मुझे {T} जाना है","{T} की फ्लाइट चाहिए","मुझे {DATE} फ्लाइट चाहिए","{F} से टिकट बुक करो"],
"zh":["我想去{T}","请订去{T}的机票","我需要{DATE}的机票","订一张从{F}出发的机票"],
"ja":["{T}へ行きたい","{T}行きのチケットをお願いします","{DATE}のフライトが必要です","{F}からの航空券を予約して"],
"ar":["أريد الذهاب إلى {T}","رحلة إلى {T} من فضلك","أحتاج رحلة {DATE}","احجز تذكرة من {F}"],
"ru":["я хочу в {T}","рейс в {T}, пожалуйста","мне нужен рейс {DATE}","забронируй билет из {F}"],
}
STATUS={
"en":["what is the status of flight {N}","is flight {N} on time","check status for {N}","has flight {N} been delayed","when does {N} land","any update on {N}","track flight {N} please","is {N} delayed"],
"es":["cuál es el estado del vuelo {N}","el vuelo {N} llega a tiempo","estado del vuelo {N} por favor","tiene retraso el vuelo {N}","cuándo aterriza el {N}","alguna novedad del vuelo {N}"],
"de":["wie ist der Status von Flug {N}","ist Flug {N} pünktlich","hat Flug {N} Verspätung","wann landet Flug {N}","wo ist Flug {N} gerade","Status von Flug {N} bitte"],
"hi":["फ्लाइट {N} का स्टेटस बताओ","क्या फ्लाइट {N} समय पर है","फ्लाइट {N} कब पहुंचेगी","फ्लाइट {N} की स्थिति क्या है","क्या फ्लाइट {N} में देरी है"],
"zh":["航班{N}的状态是什么","航班{N}准点吗","航班{N}什么时候到","请问航班{N}的状态","航班{N}晚点了吗"],
"ja":["フライト{N}の状況を教えて","{N}便は定刻ですか","フライト{N}は遅れていますか","{N}便の運航状況を教えてください","フライト{N}の到着時刻を知りたい"],
"ar":["ما هي حالة الرحلة {N}","هل الرحلة {N} في موعدها","متى تصل الرحلة {N}","هل الرحلة {N} متأخرة","ما وضع الرحلة {N}"],
"ru":["какой статус рейса {N}","рейс {N} вовремя","рейс {N} задерживается","когда прилетает рейс {N}","что с рейсом {N}"],
}
GREET={
"en":["hello","hi there","good morning","good evening","hey","hello there","hi","good afternoon","greetings","hey there"],
"es":["hola","buenos días","buenas tardes","buenas noches","hola, buenas","muy buenas","saludos","hola qué tal"],
"de":["hallo","guten Tag","guten Morgen","guten Abend","hallo zusammen","servus","moin","grüß Gott"],
"hi":["नमस्ते","हैलो","नमस्कार","सुप्रभात","शुभ संध्या","नमस्ते जी","हेलो जी","प्रणाम"],
"zh":["你好","您好","早上好","晚上好","下午好","大家好","嗨","你好啊"],
"ja":["こんにちは","おはようございます","こんばんは","どうも","もしもし","はじめまして","やあ","おはよう"],
"ar":["مرحبا","السلام عليكم","أهلا وسهلا","صباح الخير","مساء الخير","أهلا","هلا","تحية طيبة"],
"ru":["привет","здравствуйте","добрый вечер","доброе утро","добрый день","приветствую","здорово","салют"],
}
THANKS={
"en":["thanks","thank you so much","thanks a lot","great, thank you","cheers","thank you","many thanks","thanks a million"],
"es":["gracias","muchas gracias","mil gracias","gracias por todo","te lo agradezco","gracias, perfecto"],
"de":["danke","vielen Dank","danke schön","besten Dank","danke dir","herzlichen Dank"],
"hi":["धन्यवाद","शुक्रिया","बहुत धन्यवाद","आपका बहुत शुक्रिया","थैंक्स","धन्यवाद जी"],
"zh":["谢谢","非常感谢","多谢","谢谢你","太感谢了","感谢帮助"],
"ja":["ありがとう","どうもありがとうございます","ありがとうございました","助かりました","感謝します","サンキュー"],
"ar":["شكرا","شكرا جزيلا","شكرا لك","ألف شكر","جزاك الله خيرا","أشكرك"],
"ru":["спасибо","большое спасибо","спасибо вам","благодарю","огромное спасибо","спасибо большое"],
}
OOS={
"en":["what is the weather like today","tell me a joke","who won the cricket match","how do i cook pasta","play some music","what is the capital of france","order me a pizza","who is the president","what is the meaning of life","how are you doing","what time is it","translate this sentence","recommend a good movie","what is the price of gold","how tall is mount everest"],
"es":["qué tiempo hace hoy","cuéntame un chiste","quién ganó el partido","cómo se cocina la paella","pon algo de música","cuál es la capital de francia","pídeme una pizza","quién es el presidente","cuál es el sentido de la vida","qué hora es","recomiéndame una película","cuánto cuesta el oro","dime las noticias de hoy","qué altura tiene el everest","cómo estás"],
"de":["wie ist das Wetter heute","erzähl mir einen Witz","wer hat das Spiel gewonnen","wie koche ich Nudeln","spiel bitte Musik","was ist die Hauptstadt von Frankreich","bestell mir eine Pizza","wer ist der Präsident","was ist der Sinn des Lebens","wie spät ist es","empfiehl mir einen Film","was kostet Gold","was gibt es Neues","wie hoch ist der Everest","wie geht es dir"],
"hi":["आज मौसम कैसा है","मुझे एक चुटकुला सुनाओ","मैच कौन जीता","खाना कैसे बनाते हैं","कोई गाना चलाओ","फ्रांस की राजधानी क्या है","मेरे लिए पिज़्ज़ा मंगाओ","प्रधानमंत्री कौन है","जीवन का अर्थ क्या है","अभी क्या समय हुआ है","कोई अच्छी फिल्म बताओ","सोने का भाव क्या है","आज की खबरें सुनाओ","एवरेस्ट कितना ऊँचा है","आप कैसे हैं"],
"zh":["今天天气怎么样","给我讲个笑话","谁赢了比赛","怎么做饭","放一首音乐","法国的首都是哪里","帮我点一份披萨","谁是总统","生命的意义是什么","现在几点了","推荐一部好电影","黄金多少钱","今天有什么新闻","珠穆朗玛峰有多高","你好吗"],
"ja":["今日の天気はどうですか","冗談を言って","試合は誰が勝ちましたか","料理の作り方を教えて","音楽を流してください","フランスの首都はどこですか","ピザを注文して","大統領は誰ですか","人生の意味は何ですか","今何時ですか","おすすめの映画を教えて","金の値段はいくらですか","最新のニュースを教えて","エベレストの高さは","元気ですか"],
"ar":["كيف الطقس اليوم","احك لي نكتة","من فاز بالمباراة","كيف أطبخ الأرز","شغل لي موسيقى","ما هي عاصمة فرنسا","اطلب لي بيتزا","من هو الرئيس","ما معنى الحياة","كم الساعة الآن","رشح لي فيلما جيدا","كم سعر الذهب","ما هي أخبار اليوم","كم ارتفاع إيفرست","كيف حالك"],
"ru":["какая сегодня погода","расскажи анекдот","кто выиграл матч","как приготовить борщ","включи музыку","какая столица франции","закажи мне пиццу","кто сейчас президент","в чём смысл жизни","который час","посоветуй хороший фильм","сколько стоит золото","расскажи новости","какая высота эвереста","как дела"],
}
OOS_CITY={ # "weather in {C}" style sentences with a city that is not a booking
"en":["what is the weather in {C}","what is the population of {C}","tell me about the history of {C}","best restaurants in {C}"],
"es":["qué tiempo hace en {C}","cuál es la población de {C}","cuéntame la historia de {C}","mejores restaurantes en {C}"],
"de":["wie ist das Wetter in {C}","wie viele Einwohner hat {C}","erzähl mir die Geschichte von {C}","beste Restaurants in {C}"],
"hi":["{C} में मौसम कैसा है","{C} की जनसंख्या कितनी है","मुझे {C} का इतिहास बताओ","{C} में सबसे अच्छे रेस्तरां"],
"zh":["{C}的天气怎么样","{C}有多少人口","给我讲讲{C}的历史","{C}最好的餐厅"],
"ja":["{C}の天気はどうですか","{C}の人口はどれくらいですか","{C}の歴史を教えて","{C}の人気レストラン"],
"ar":["كيف الطقس في {C}","كم عدد سكان {C}","احك لي عن تاريخ {C}","أفضل المطاعم في {C}"],
"ru":["какая погода в {C}","сколько жителей в {C}","расскажи историю {C}","лучшие рестораны в {C}"],
}
OOS_X={
"en":["what is the exchange rate of the euro","which phone is the best","what day of the week is it","what is the date today","which language is the hardest","how many people live in india"],
"es":["cuál es el tipo de cambio del euro","qué teléfono es el mejor","qué día de la semana es hoy","qué fecha es hoy","cuál es el idioma más difícil","cuánta gente vive en la india"],
"de":["wie ist der Wechselkurs des Euro","welches Handy ist das beste","welcher Wochentag ist heute","welches Datum ist heute","welche Sprache ist am schwersten","wie viele Menschen leben in Indien"],
"hi":["यूरो का विनिमय दर क्या है","कौन सा फोन सबसे अच्छा है","आज कौन सा दिन है","आज की तारीख क्या है","सबसे कठिन भाषा कौन सी है","भारत में कितने लोग रहते हैं"],
"zh":["欧元的汇率是多少","哪款手机最好","今天星期几","今天几号","哪种语言最难","印度有多少人口"],
"ja":["ユーロの為替レートはいくらですか","どの携帯電話が一番いいですか","今日は何曜日ですか","今日は何日ですか","一番難しい言語は何ですか","インドの人口はどれくらいですか"],
"ar":["ما هو سعر صرف اليورو","أي هاتف هو الأفضل","ما هو اليوم من الأسبوع","ما هو تاريخ اليوم","ما هي أصعب لغة","كم عدد سكان الهند"],
"ru":["какой курс евро","какой телефон лучше","какой сегодня день недели","какая сегодня дата","какой язык самый сложный","сколько людей живёт в индии"],
}
ANN={"book":None}
def fnum():
    p=random.choice(["AI","6E","UK","SG","QR","EK","LH","BA"]); n=random.randint(100,999)
    s=f"{p}{n}"; return s.lower() if random.random()<0.25 else s
def datefill(l,dt):
    t,pre,post=dt; return f"{pre}[{t}](date){post}"
def book(l,frame,F,T,dt):
    s=frame
    if "{DATE}" in s and dt is not None:
        text,pre,post=dt
        if l=="ru" and s.count("на {DATE}"): s=s.replace("на {DATE}",datefill(l,("%s"%text,"на " if pre=="" else pre,"")) if False else "{DATE}")
        s=s.replace("{DATE}",datefill(l,dt))
    if F is not None: s=s.replace("{F}",f"[{city(F,l,'from')}](from)")
    if T is not None: s=s.replace("{T}",f"[{city(T,l,'to')}](to)")
    return s
def main():
    base,out=sys.argv[1],sys.argv[2]; per=int(sys.argv[3]) if len(sys.argv)>3 else 12
    src=open(base,encoding="utf-8").read().split("\n")
    # keep everything but the example lines of the hand-written domain; examples are re-emitted per intent block
    keep=[]; cur=None
    for ln in src:
        if ln.startswith("intent "): cur=ln.split()[1]
        elif ln.startswith("act "): cur=None
        if ln.startswith("  example:"): continue
        keep.append((cur,ln))
    ex={k:[] for k in ["book_flight","check_status","out_of_scope","greet","thanks"]}
    cities=list(C); seen=set()
    for l in LANGS:
        dates=D[l]
        for frame in BOOK[l]:
            n=0; tries=0
            while n<per and tries<per*20:
                tries+=1
                F,T=random.sample(cities,2); dt=random.choice(dates)
                if "{DATE}" not in frame: dt=None
                s=book(l,frame,F,T,dt)
                if s.lower() in seen: continue
                seen.add(s.lower()); ex["book_flight"].append(s); n+=1
        for frame in PARTIAL[l]:
            for _ in range(per//4):
                F,T=random.sample(cities,2); s=book(l,frame,F,T,random.choice(dates))
                if s.lower() not in seen: seen.add(s.lower()); ex["book_flight"].append(s)
        for frame in STATUS[l]:
            for _ in range(per//2):
                s=frame.replace("{N}",f"[{fnum()}](flight_no)")
                if s.lower() not in seen: seen.add(s.lower()); ex["check_status"].append(s)
        def variants(items,pairs):
            out=[]
            for s in items:
                out+= [s, s+"!", s[:1].upper()+s[1:], s[:1].upper()+s[1:]+"!"]
            for _ in range(pairs):
                a,b=random.sample(items,2); out.append(a+", "+b)
            return out
        for lst,key in ((GREET,"greet"),(THANKS,"thanks")):
            for s in variants(lst[l],24):
                if s.lower() not in seen: seen.add(s.lower()); ex[key].append(s)
        for frame in ("[{T}](to)","[{D}](date)"):
            for k in cities:
                for dt in (dates if "date" in frame else [None]):
                    t=frame.replace("{T}",city(k,l,"to")).replace("{D}",dt[0] if dt else "") if dt is None or True else ""
                    if dt is not None and (dt[1] or dt[2]): t=dt[1]+"[%s](date)"%dt[0]+dt[2]
                    if t.lower() not in seen: seen.add(t.lower()); ex["book_flight"].append(t)
        for _ in range(8):
            s=f"[{fnum()}](flight_no)"
            if s.lower() not in seen: seen.add(s.lower()); ex["check_status"].append(s)
        for s in OOS[l]+OOS_X[l]+[x+"?" for x in OOS_X[l]]+[x+"?" for x in OOS[l]]+[x[:1].upper()+x[1:] for x in OOS[l]]:
            if s.lower() not in seen: seen.add(s.lower()); ex["out_of_scope"].append(s)
        for frame in OOS_CITY[l]:
            for k in cities:
                s=frame.replace("{C}",city(k,l,"to"))
                if s.lower() not in seen: seen.add(s.lower()); ex["out_of_scope"].append(s)
    res=[]; 
    for cur,ln in keep:
        res.append(ln)
        if cur in ex and ln.startswith("intent "):
            # a block: put the examples right after the header lines of the intent (after the ask lines)
            pass
    # place examples after the last non-example line of each intent block
    outl=[]; i=0; lines=[l for _,l in keep]; curs=[c for c,_ in keep]
    n=len(lines)
    while i<n:
        outl.append(lines[i])
        c=curs[i]
        if lines[i].startswith("intent ") and c in ex:
            j=i+1
            while j<n and curs[j]==c and not lines[j].startswith("act ") and lines[j].strip()!="" : outl.append(lines[j]); j+=1
            for s in ex[c]: outl.append("  example: "+s)
            i=j; continue
        i+=1
    head="# polyglot_big.knl -- GENERATED by make_corpus.py from polyglot.knl: the same domain with a large generated training corpus\n# (%d examples in 8 languages).  Use it instead of polyglot.knl:  knlpai train data/polyglot_big.knl -o big.knm\n"%sum(len(v) for v in ex.values())
    open(out,"w",encoding="utf-8").write(head+"\n".join(outl))
    for k,v in ex.items(): print(k,len(v))
if __name__=="__main__": main()
