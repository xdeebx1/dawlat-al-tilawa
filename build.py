# -*- coding: utf-8 -*-
"""مولّد موقع «دولة التلاوة» — صفحات ثابتة (HTML/CSS) بلا أي اعتماد خارجي
سوى مشغّل يوتيوب الرسمي للبرنامج.

قاعدة الصور: img/portraits/<رقم المتسابق في كشف الوزارة>.jpg
لتبديل صورة ببورتريه أوضح: استبدل الملف بنفس الاسم، لا تعديل على الكود.
"""
import os, json, html, re

AR = "٠١٢٣٤٥٦٧٨٩"
def ar(x):
    return "".join(AR[int(c)] if c.isdigit() else c for c in str(x))

# ---------------------------------------------------------------- البيانات
# كشف المتسابقين الـ٣٢ بالترتيب الرسمي (الصفحة الرسمية للبرنامج عبر مصراوي، ١٢ نوفمبر ٢٠٢٦)
NAMES = [
 "إبراهيم الكحلاوي","عبد الرحمن فرج","السيد راشد","نور الريس","عوض الفردي","أيمن علام",
 "عبد الرحمن عبد الله","عبد الرحمن أبو فايد","محمد عبد الرحمن","يوسف الصواف","الحسن بركات",
 "الحسين بركات","نصر السيد نصر","بدر البدري","محمد رضا العشري","عباس العيسوي",
 "يوسف عبده رعنة","فياض أحمد فياض","أحمد حسام الدين","محمود محمد خليفة","محمد محمود الخولي",
 "أحمد أشرف سرور","مصطفى حمودة","ربيع إسماعيل خطاب","محمد أبو ليلة","محمود الإمام",
 "محمد أيمن عبد العزيز","علي ياسين التهامي","محمود هاشم","حسن الأصمعي","محمود غرابة","محمد الطباخ",
]

# حقائق موثّقة فقط. ما ليس هنا لا يُكتب.
CONTESTANTS = {}
CONTESTANTS[16] = dict(gov="المنوفية", ep=11, total=275, parts=(99,77,99), rank=1,
                       note="أعلى تقييم في الموسم حتى الحلقة الحادية عشرة")
CONTESTANTS[30] = dict(ep=11, total=274, rank=2)
CONTESTANTS[24] = dict(ep=11, total=273, rank=3)
CONTESTANTS[20] = dict(ep=11, total=272, rank=4)
CONTESTANTS[18] = dict(ep=11, total=271, rank=5, note="غادر المسابقة في الحلقة الحادية عشرة")

# (رقم، يوم، تاريخ، فيديو الحلقة الكاملة، ملاحظة)
EPISODES = [
 (1,"الجمعة","١٣ نوفمبر ٢٠٢٦",None,None),
 (2,"السبت","١٤ نوفمبر ٢٠٢٦",None,None),
 (3,"الجمعة","٢٠ نوفمبر ٢٠٢٦",None,None),
 (4,"السبت","٢١ نوفمبر ٢٠٢٦",None,None),
 (5,"الجمعة","٢٧ نوفمبر ٢٠٢٦","MZLq1ld9UEE",None),
 (6,"السبت","٢٨ نوفمبر ٢٠٢٦",None,None),
 (7,"الجمعة","٤ ديسمبر ٢٠٢٦","N_8qpmH_onA",None),
 (8,"السبت","٥ ديسمبر ٢٠٢٦","MgnUa14BL-8",None),
 (9,"الجمعة","١١ ديسمبر ٢٠٢٦","TZJJ1xnLPek",None),
 (10,"السبت","١٢ ديسمبر ٢٠٢٦","fwWr7aJDb44",None),
 (11,"الجمعة","١٨ ديسمبر ٢٠٢٦","HWUK290-CkE","المرحلة الثالثة — المواضع الإلزامية"),
]

EP11_RESULTS = [(1,16,275,(99,77,99)),(2,30,274,None),(3,24,273,None),(4,20,272,None),(5,18,271,None)]

# تلاوات منشورة على القناة الرسمية (العنوان كما نشره البرنامج)
CLIPS = [
 ("tATR0eWCSxY","الشيخ عباس يبهر لجنة دولة التلاوة.. وصوته وإحساسه يخطفان القلوب",16),
 ("ICz09CpB0rQ","تلاوة خاشعة من سورة البقرة.. الشيخ ربيع إسماعيل يخطف الأنظار",24),
 ("i8mJCXWPlGQ","مدرسة المنشاوي.. لجنة التحكيم تنبهر بتلاوة ربيع إسماعيل",24),
 ("qi9Y1AaZKg8","تلاوة خاشعة من سورة البقرة بصوت السيد راشد.. وتكريم خاص للشيخ علي حزين",3),
 ("2YJCurFegKA","تلاوة خاشعة من سورة الأنعام بصوت عبد الرحمن فرج حافظ.. وإشادة كبيرة من اللجنة",2),
 ("-tXecvcYhzw","«خامة صوت رائعة».. تعليق لجنة التحكيم على تلاوة نور الريس",4),
 ("WHkBN0_z9ng","من التوتر إلى الإبهار.. محمد رضا العشري يفاجئ لجنة التحكيم في سورة الزمر",15),
 ("E-ImkORFDVs","لما لجنة التحكيم طلبت من الشيخ محمد الخولي يقلد عمالقة التلاوة.. النتيجة أذهلت الجميع",21),
 ("YnNG7fpacOM","الشيخ حسين بركات جمع ٤ مقامات في تلاوة واحدة.. ورد فعل اللجنة كان مذهلًا",12),
 ("LbAJ8kCGKOE","«صوتك جميل ودافي ويمس القلب».. الشيخ محمد أيمن أبهر لجنة التحكيم",27),
 ("lO_EeP75cy0","«ما شاء الله عليك.. إيه الإبداع ده؟» لجنة التحكيم تنبهر بتلاوة الشيخ إبراهيم",None),
 ("xhGY_2aqITE","الشيخ محمود يبهر لجنة التحكيم.. «الأطفال تفوقوا على الشباب»",None),
 ("Oj7OyMqb2Vg","الشيخ حسن يبهر لجنة التحكيم بالتلاوة والابتهال.. وأولاده يفاجئونه على المسرح",None),
 ("VYe0mypwJ9M","مواجهة نارية في سورة الفيل لحسم المتأهل.. لحظة إعلان النتائج",None),
 ("Bb4L68_oROQ","لما اجتمع جمال القرآن مع أسرار المقامات.. اللجنة لم تتمالك إعجابها",None),
 ("66pIVq_nnes","حنجرة ذهبية وصوت ندي.. عضو اللجنة يستعرض ٨ مقامات في ٣٠ ثانية",None),
 ("tDcNQlcv9vg","«سيب نفسك مع القرآن».. تلاوة تبهر لجنة التحكيم",None),
 ("Fxr1-dHbvEg","«مولاي إني ببابك قد بسطت يدي».. ابتهال بصوت أحمد العمري",None),
 ("8vnN9_g5RKA","انقسام مفاجئ في لجنة التحكيم.. من حسم المواجهة بين الخولي والعشري؟",None),
 ("u_qOlUClmt0","من ٢٥ ألف متسابق إلى المواجهة النهائية.. حلم قارئ ينتهي وفرحة آخر تكتمل",None),
 ("ICJHwsKF6uE","«حلاوة أجرها أنستني مرارة ألمها».. قصة عن الصبر والرضا",None),
 ("ZKTmEp4H69E","صوت الشيخ بلال في مدح الرسول ﷺ يخطف القلوب",None),
 ("oafdeJ3FqHw","«من سنّ في الإسلام سنة حسنة فله أجرها».. قصة مؤثرة",None),
 ("0SKoaK_BWTg","مفاجأة عودة الشيخ محمد أحمد حسن.. ورسالة مؤثرة من مصطفى حسني",None),
]

JUDGES = ["حسن عبد النبي","طه النعماني","د. طه عبد الوهاب","مصطفى حسني"]
CHANNELS = ["الحياة","CBC","الناس","مصر قرآن كريم","WATCH IT"]

def num_name(n):
    return NAMES[n-1]

def clip_slug(vid):
    return "tilawa-" + vid.replace("-","_")

# ---------------------------------------------------------------- الموسم الأول (بيانات)
S1 = json.load(open("s1.json", encoding="utf-8"))
S1_STAGE = {1:"التصفية التمهيدية", 2:"مرحلة اختيار المواضع", 3:"المرحلة الإلزامية",
            4:"المواجهات الثنائية", 5:"المراحل قبل النهائية", 6:"الثمانية الكبار"}

def s1_short(name):
    return name.split("(")[0].strip()

# ---------------------------------------------------------------- الهيكل
SITE = "https://dawlat-al-tilawa.vercel.app/"
OGIMG = SITE + "img/og.png"
OGALT = "شعار دولة التلاوة — ذهبي على أسود"

def head(title, desc="الموقع الرسمي لبرنامج دولة التلاوة — وزارة الأوقاف المصرية والشركة المتحدة للخدمات الإعلامية"):
    t = html.escape(title, quote=True)
    ds = html.escape(desc, quote=True)
    return f"""<!doctype html>
<html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{ds}">
<link rel="canonical" href="{SITE}<!--OGURL-->">
<meta property="og:type" content="website">
<meta property="og:site_name" content="دولة التلاوة">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{ds}">
<meta property="og:url" content="{SITE}<!--OGURL-->">
<meta property="og:image" content="{OGIMG}">
<meta property="og:image:secure_url" content="{OGIMG}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{OGALT}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{ds}">
<meta name="twitter:image" content="{OGIMG}">
<meta name="twitter:image:alt" content="{OGALT}">
<link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="img/favicon-512.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<meta name="theme-color" content="#0A1A38">
<link rel="preload" as="image" href="img/hero-team-1600.jpg" media="(min-width:901px)"><link rel="preload" as="font" type="font/woff2" href="fonts/Cairo-arabic.woff2" crossorigin><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="responsive.css"><link rel="stylesheet" href="theme.css">
</head><body>
<input type="checkbox" id="navtog" class="navtog" aria-label="القائمة">
<header class="site"><div class="wrap">
  <label for="navtog" class="navburger" aria-label="فتح القائمة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg></label>
  <a class="brand" href="index.html">
    <span class="logo-plate"><img src="img/logo-dark.png" alt="دولة التلاوة" width="100" height="59"></span>
    <span><strong class="brandline">الموقع الرسمي</strong><small>وزارة الأوقاف المصرية · المتحدة للخدمات الإعلامية</small></span>
  </a>
  <nav class="main">@@NAV@@<a class="searchpill" href="search.html">ابحث في الموقع</a></nav>
</div></header>
<label for="navtog" class="navscrim" aria-hidden="true"></label>
<nav class="drawer" aria-label="قائمة الموقع">
  <div class="drawtop"><label for="navtog" class="navclose" aria-label="إغلاق القائمة"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></label></div>
  <div class="navlinks">@@NAV@@</div>
  <a class="searchpill" href="search.html">ابحث في الموقع</a>
</nav>
"""

FOOT = """
<footer class="site"><div class="wrap">
  <div>
    <span class="logo-plate foot"><img src="img/logo-dark.png" alt="دولة التلاوة" width="132" height="78"></span>
    <h5>دولة التلاوة</h5>
    <p>الموقع الرسمي لبرنامج «دولة التلاوة» الذي تنتجه وزارة الأوقاف المصرية بالتعاون مع الشركة المتحدة للخدمات الإعلامية، لاكتشاف المواهب القرآنية الشابة وإحياء المدرسة المصرية في الترتيل والتجويد.</p>
  </div>
  <div><h5>الموسم الثاني</h5><ul><li><a href="episodes.html">الحلقات</a></li><li><a href="contestants.html">المتسابقون</a></li><li><a href="tilawat.html">التلاوات</a></li><li><a href="about.html">عن البرنامج</a></li></ul></div>
  <div><h5>الموسم الأول</h5><ul><li><a href="season-1.html">متسابقو الموسم الأول</a></li><li><a href="about.html#s1">عن الموسم الأول</a></li><li><a href="about.html#winners">الفائزون</a></li></ul></div>
  <div><h5>المشاهدة</h5><ul>
    <li><a href="https://www.youtube.com/@dawleteltlawa" target="_blank" rel="noopener">قناة البرنامج على يوتيوب</a></li>
    <li><a href="https://www.watchit.com/watch/ar/shows/-دولة-التلاوة/shows-252" target="_blank" rel="noopener">WATCH IT</a></li>
    <li><a href="https://awkafonline.gov.eg" target="_blank" rel="noopener">وزارة الأوقاف المصرية</a></li>
  </ul></div>
</div>
<div class="rule"><span>© ٢٠٢٦ وزارة الأوقاف المصرية — الشركة المتحدة للخدمات الإعلامية · إنتاج: United Studios</span><span>جميع التلاوات والحلقات تُشاهد من قناة البرنامج الرسمية</span></div>
</footer></body></html>
"""

def player(vid, title):
    return f"""<div class="ytwrap"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" title="{html.escape(title)}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>"""

def portrait(n, alt=None, cls="arch"):
    return f"""<div class="{cls}"><div><img src="img/portraits/{n:02d}.jpg" alt="{html.escape(alt or num_name(n))}"></div></div>"""

def pcard(n):
    c = CONTESTANTS.get(n, {})
    sub = c.get("gov") or "الموسم الثاني"
    tail = f"الدرجة {ar(c['total'])}" if c.get("total") else f"رقم {ar(n)} في كشف المتسابقين"
    return f"""<a class="pcard" href="contestant-{n}.html">{portrait(n)}<h4>{html.escape(num_name(n))}</h4><div class="gov">{sub}</div><div class="n">{tail}</div></a>"""

def ecard(e):
    n, day, date, vid, note = e
    if vid:
        ph = f"""<div class="ph" style="background-image:url('img/yt/max-{vid}.jpg')"><div class="play"><i>▶</i></div><span class="num">الحلقة {ar(n)}</span></div>"""
        tail = '<span>الحلقة كاملة</span>'
    else:
        ph = f"""<div class="ph nostill"><span class="plate"><span class="bignum">{ar(n)}</span></span><span class="num">الحلقة {ar(n)}</span></div>"""
        tail = ''
    return f"""<a class="ecard" href="episode-{n}.html">{ph}<div class="bd"><h4>الحلقة {ar(n)}</h4><div class="m"><span>{day} {date}</span>{tail}</div></div></a>"""

def trow(vid, title, n=None, extra=""):
    who = f'<small>{html.escape(num_name(n))}</small>' if n else ""
    return f"""<a class="trow" href="{clip_slug(vid)}.html"><div class="pl">▶</div><div class="ti">{html.escape(title[:78])}{'…' if len(title)>78 else ''}{who}</div><div class="ep">{extra}</div><div class="sc">شاهد</div></a>"""

def crumb(parts):
    inner = "<s>/</s>".join(f"<b>{html.escape(p)}</b>" if i == len(parts)-1 else f"<span>{html.escape(p)}</span>" for i,p in enumerate(parts))
    return f'<div class="crumb"><div class="wrap">{inner}</div></div>'

# ---------------------------------------------------------------- الرئيسية
def build_index():
    stats = [(ar(32),"متسابقًا في الموسم الثاني"),(ar(11),"حلقة معروضة حتى الآن"),(ar(25000),"طلب مشاركة"),("٢","مليون جنيه جوائز")]
    s = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a,b in stats)
    eps = "".join(ecard(e) for e in EPISODES[-3:][::-1])
    ppl = "".join(pcard(n) for n in [16,30,24,20,15,21,12,3])
    tls = "".join(trow(v,t,n,"تلاوة") for v,t,n in CLIPS[:5])
    body = f"""{crumb(["الرئيسية"])}
<section class="hero">
  <div class="bg" style="background-image:url('img/hero-team-1600.jpg')"></div><div class="veil"></div>
  <div class="wrap">
    <div class="hi"><img src="img/hero-icon.png" alt="" width="96" height="128"></div>
    <h1 class="title">دولة التلاوة</h1>
    <p class="lede">أهلاً بكم في الموقع الرسمي لمسابقة دولة التلاوة.</p>
    <div class="cta"><a class="btn gold checkbtn" href="episodes.html"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 6h16v12H4z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M7.5 12.2l2.6 2.6 5-5.4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>ابدأ المشاهدة</a></div>
    <div class="stats two"><div><b>٣٢</b><span>متسابقًا في الموسم الثاني</span></div><div><b>١١</b><span>حلقة معروضة حتى الآن</span></div></div>
  </div>
</section>
<div class="nextband"><div class="wrap">
  <div class="lead"><span class="pulse"></span><div><b>الحلقة الثانية عشرة — السبت ١٩ ديسمبر، ٩:٠٠ مساءً</b><br><span>على قنوات الحياة وCBC والناس ومصر قرآن كريم، ومنصة WATCH IT</span></div></div>
  <div class="chan">{''.join(f'<i>{c}</i>' for c in CHANNELS)}</div>
</div></div>
<section class="sec"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">أرشيف البرنامج</span><h2>الموسمان</h2></div><a class="more" href="episodes.html">كل الحلقات</a></div>
  <div class="seasons">
    <div class="scard"><div class="ph" style="background-image:url('img/hero2.jpg')"><span class="tag">الموسم الأول · ٢٠٢٥/٢٠٢٦</span></div>
      <div class="bd"><h3>الموسم الأول</h3>
        <ul><li>بداية العرض <b>١٤ نوفمبر ٢٠٢٥</b></li><li>عدد الحلقات <b>٢٧</b></li><li>جوائز المركز الأول <b>مليون جنيه لكل فرع</b></li></ul>
        <div class="win">الفائزون: <em>أشرف سيف</em> في الترتيل، و<em>محمد كامل</em> في التجويد، و<em>عمر علي عوض</em> بجائزة الجمهور.</div>
        <a class="open" href="about.html#s1">تفاصيل الموسم الأول</a></div></div>
    <div class="scard"><div class="ph" style="background-image:url('img/keyart.jpg')"><span class="tag live">جارٍ الآن · الموسم الثاني</span></div>
      <div class="bd"><h3>الموسم الثاني</h3>
        <ul><li>انطلاق العرض <b>الجمعة ١٣ نوفمبر ٢٠٢٦</b></li><li>عدد المتسابقين <b>٣٢</b></li><li>الموعد <b>الجمعة والسبت ٩ مساءً</b></li></ul>
        <div class="win">جوائز الموسم <em>مليوني جنيه</em>: مليون لكل فائز أول في الترتيل والتجويد، مع تسجيل المصحف كاملًا بصوت الفائزين.</div>
        <a class="open" href="episodes.html">تابع الموسم الثاني</a></div></div>
  </div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">الموسم الثاني</span><h2>أحدث الحلقات</h2></div><a class="more" href="episodes.html">كل الحلقات</a></div>
  <div class="eps">{eps}</div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">الموسم الثاني</span><h2>المتسابقون</h2></div><a class="more" href="contestants.html">كل المتسابقين</a></div>
  <div class="people">{ppl}</div>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">من قناة البرنامج</span><h2>أحدث التلاوات</h2></div><a class="more" href="tilawat.html">كل التلاوات</a></div>
  <div class="tlist">{tls}</div>
</div></section>
"""
    return head("دولة التلاوة — الموقع الرسمي",
                "الموقع الرسمي لمسابقة دولة التلاوة: الحلقات والتلاوات ومتسابقو الموسمين، من وزارة الأوقاف المصرية والشركة المتحدة للخدمات الإعلامية.") + body + FOOT

# ---------------------------------------------------------------- الحلقات
def build_episodes():
    cards = "".join(ecard(e) for e in EPISODES[::-1])
    body = f"""{crumb(["الرئيسية","الحلقات"])}
<section class="sec"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">الموسم الثاني</span><h1>الحلقات</h1></div><span class="dim" style="font-family:Kufi;font-size:12px">{ar(11)} حلقة معروضة</span></div>
  <div class="eps">{cards}</div>
  <p class="dim" style="margin-top:26px;font-family:Kufi;font-size:12px">تُعرض الحلقة الثانية عشرة السبت ١٩ ديسمبر ٢٠٢٦ في التاسعة مساءً. الحلقات الكاملة متاحة على قناة البرنامج الرسمية على يوتيوب.</p>
</div></section>"""
    return head("الحلقات — دولة التلاوة",
                "حلقات الموسم الثاني من دولة التلاوة: مواعيد العرض والدرجات والمتأهلون، وصفحة لكل حلقة.") + body + FOOT

def build_episode(n):
    e = EPISODES[n-1]
    _, day, date, vid, note = e
    rows = ""
    if n == 11:
        rows = "".join(
            f"""<tr><td class="nm">{ar(r)}. <a href="contestant-{cn}.html">{html.escape(num_name(cn))}</a></td>
            <td>{(' · '.join(ar(p) for p in parts)) if parts else '—'}</td><td class="pt">{ar(t)} <s>درجة</s></td></tr>"""
            for r,cn,t,parts in EP11_RESULTS)
        results = f"""<div class="sec-head" style="margin-top:44px"><div class="l"><span class="kicker">نتيجة الحلقة</span><h2>ترتيب المتسابقين</h2></div></div>
        <table class="tbl2"><thead><tr><th>المتسابق</th><th>تقييم اللجنة</th><th>المجموع</th></tr></thead><tbody>{rows}</tbody></table>
        <p class="dim" style="margin-top:14px;font-family:Kufi;font-size:11.5px">تقييم لجنة التحكيم من ثلاثة أعضاء، والمجموع من ٣٠٠.</p>"""
    else:
        results = ""

    related = "".join(trow(v,t,cn,"تلاوة") for v,t,cn in CLIPS[:3])
    if vid:
        watch = player(vid, f"الحلقة {ar(n)} — دولة التلاوة")
        airp = "وتُتاح الحلقة الكاملة على قناة البرنامج الرسمية على يوتيوب."
    else:
        watch = f"""
    <div class="player2"><div class="k">الحلقة {ar(n)}</div><h2>الحلقة الكاملة</h2>
    <p style="color:#DCE4F2">الحلقة الكاملة لم تُضف إلى الموقع بعد.</p></div>"""
        airp = "ولم تُضف الحلقة الكاملة إلى الموقع بعد."

    body = f"""{crumb(["الرئيسية","الحلقات",f"الحلقة {ar(n)}"])}
<section class="sec"><div class="wrap">
  <div class="two">
    <div>
      <span class="kicker">الموسم الثاني{(' · ' + note) if note else ''}</span>
      <h1 style="font-family:Ruqaa;font-size:52px;line-height:1.4;padding-top:6px;margin:6px 0 18px">الحلقة {ar(n)}</h1>
      <div class="chips"><span class="chip2 gold">{day} {date}</span><span class="chip2">٩:٠٠ مساءً</span>{'<span class="chip2 ok">الحلقة كاملة</span>' if vid else ''}</div>
      <div class="facts"><div><b>{ar(n)}</b><span>ترتيب الحلقة في الموسم</span></div><div><b>{day}</b><span>يوم العرض</span></div><div><b>٩:٠٠</b><span>مساءً بتوقيت القاهرة</span></div></div>
      <p style="font-size:16.5px;color:#3E3420">تُعرض الحلقات على قنوات الحياة وCBC والناس ومصر قرآن كريم، وعلى منصة WATCH IT، {airp}</p>
    </div>
    <div>{watch}</div>
  </div>
  {results}
  <div class="sec-head" style="margin-top:44px"><div class="l"><span class="kicker">من قناة البرنامج</span><h2>تلاوات مختارة</h2></div><a class="more" href="tilawat.html">كل التلاوات</a></div>
  <div class="tlist">{related}</div>
</div></section>"""
    return head(f"الحلقة {ar(n)} — دولة التلاوة",
                f"الحلقة {ar(n)} من الموسم الثاني لدولة التلاوة — {day} {date}، وتلاواتها المختارة.") + body + FOOT

# ---------------------------------------------------------------- المتسابقون
def build_contestants():
    cards = "".join(pcard(n) for n in range(1,33))
    body = f"""{crumb(["الرئيسية","المتسابقون"])}
<section class="sec"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">الموسم الثاني</span><h1>المتسابقون الـ٣٢</h1></div><span class="dim" style="font-family:Kufi;font-size:12px">بالترتيب الرسمي لكشف الوزارة</span></div>
  <div class="people">{cards}</div>
  <p class="dim" style="margin-top:26px;font-family:Kufi;font-size:11.5px">الصور من الكشف الرسمي للمتسابقين الذي نشرته الصفحة الرسمية للبرنامج.</p>
</div></section>"""
    return head("المتسابقون — دولة التلاوة",
                "كشف المتسابقين الـ٣٢ في الموسم الثاني من دولة التلاوة بالترتيب الرسمي، وصفحة لكل متسابق.") + body + FOOT

def build_contestant(n):
    c = CONTESTANTS.get(n, {})
    name = num_name(n)
    chips = [f'<span class="chip2 gold">{c["gov"]}</span>'] if c.get("gov") else []
    if c.get("ep"): chips.append(f'<span class="chip2">الحلقة {ar(c["ep"])}</span>')
    if c.get("rank") == 1: chips.append('<span class="chip2 ok">الأول في الحلقة</span>')
    if c.get("total") and c.get("rank") and c["rank"] > 1: chips.append(f'<span class="chip2">المركز {ar(c["rank"])} في الحلقة</span>')
    if c.get("note"): chips.append(f'<span class="chip2">{html.escape(c["note"])}</span>')
    facts = ""
    if c.get("total"):
        parts = " · ".join(ar(p) for p in c["parts"]) if c.get("parts") else "—"
        facts = f"""<div class="facts"><div><b>{ar(c["total"])}</b><span>المجموع من ٣٠٠</span></div><div><b>{parts}</b><span>تقييم أعضاء اللجنة</span></div><div><b>{ar(c["rank"])}</b><span>ترتيبه في الحلقة</span></div></div>"""
    mine = [(v,t) for v,t,cn in CLIPS if cn == n]
    tl = ""
    if mine:
        tl = f"""<div class="sec-head" style="margin-top:44px"><div class="l"><span class="kicker">من القناة الرسمية</span><h2>تلاواته</h2></div></div>
        <div class="tlist">{''.join(trow(v,t,None,'تلاوة') for v,t in mine)}</div>"""
    pcls = " bare" if not facts and not tl else ""
    body = f"""{crumb(["الرئيسية","المتسابقون",name])}
<section class="sec"><div class="wrap"><div class="profile{pcls}">
  <div class="portrait"><span class="no">رقم {ar(n)} في كشف المتسابقين</span><div class="frame"><div><img src="img/portraits/{n:02d}.jpg" alt="{html.escape(name)}"></div></div></div>
  <div>
    <span class="kicker">الموسم الثاني · دولة التلاوة</span>
    <h1>{html.escape(name)}</h1>
    <div class="chips">{''.join(chips)}</div>
    {facts}
    <p style="font-size:16.5px;color:#3E3420">من المتسابقين الـ٣٢ في الموسم الثاني من «دولة التلاوة»، وفق الكشف الرسمي الذي نشرته الصفحة الرسمية للبرنامج في ١٢ نوفمبر ٢٠٢٦.</p>
  </div>
</div>
{tl}
<div class="sec-head" style="margin-top:44px"><div class="l"><span class="kicker">الموسم الثاني</span><h2>متسابقون آخرون</h2></div><a class="more" href="contestants.html">كل المتسابقين</a></div>
<div class="people">{''.join(pcard(x) for x in [((n % 32) + 1), ((n+7) % 32) + 1, ((n+15) % 32) + 1, ((n+23) % 32) + 1])}</div>
</div></section>"""
    return head(f"{name} — دولة التلاوة",
                f"{name} — المتسابق رقم {ar(n)} في كشف الموسم الثاني لدولة التلاوة.") + body + FOOT

# ---------------------------------------------------------------- التلاوات
def build_tilawat():
    rows = "".join(trow(v,t,n,"تلاوة") for v,t,n in CLIPS)
    body = f"""{crumb(["الرئيسية","التلاوات"])}
<section class="sec"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">من قناة البرنامج الرسمية</span><h1>التلاوات</h1></div><span class="dim" style="font-family:Kufi;font-size:12px">{ar(len(CLIPS))} تلاوة</span></div>
  <div class="tlist">{rows}</div>
  <p class="dim" style="margin-top:26px;font-family:Kufi;font-size:11.5px">كل التلاوات تُشاهد من مشغّل يوتيوب الرسمي للبرنامج، دون إعادة نشر.</p>
</div></section>"""
    return head("التلاوات — دولة التلاوة",
                "تلاوات من قناة برنامج دولة التلاوة الرسمية على يوتيوب، تُشاهد من مشغّل يوتيوب الرسمي.") + body + FOOT

def build_tilawa(vid, title, n):
    who = f'<a class="chip2 gold" href="contestant-{n}.html">{html.escape(num_name(n))}</a>' if n else ""
    others = "".join(trow(v,t,cn,"تلاوة") for v,t,cn in CLIPS[:4] if v != vid)
    body = f"""{crumb(["الرئيسية","التلاوات",title[:40]])}
<section class="sec"><div class="wrap"><div class="two">
  <div>
    <span class="kicker">تلاوة · الموسم الثاني</span>
    <h1 style="font-family:Ruqaa;font-size:44px;line-height:1.5;padding-top:8px;margin:6px 0 18px">{html.escape(title)}</h1>
    <div class="chips">{who}<span class="chip2">من قناة البرنامج الرسمية</span></div>
    <p class="dim" style="margin-top:22px;font-family:Kufi;font-size:12px">العنوان كما نشره البرنامج على قناته الرسمية. التشغيل من مشغّل يوتيوب الرسمي.</p>
    <a class="link" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">شاهد على يوتيوب</a>
  </div>
  <div>{player(vid, title)}</div>
</div>
<div class="sec-head" style="margin-top:44px"><div class="l"><span class="kicker">المزيد</span><h2>تلاوات أخرى</h2></div><a class="more" href="tilawat.html">كل التلاوات</a></div>
<div class="tlist">{others}</div>
</div></section>"""
    return head(title[:60] + " — دولة التلاوة",
                (title[:110] + " — تلاوة من قناة برنامج دولة التلاوة الرسمية.")) + body + FOOT

# ---------------------------------------------------------------- عن البرنامج
def build_about():
    judges = "".join(f'<li>{html.escape(j)}</li>' for j in JUDGES)
    chans = "".join(f'<i>{c}</i>' for c in CHANNELS)
    body = f"""{crumb(["الرئيسية","عن البرنامج"])}
<section class="sec"><div class="wrap">
  <span class="kicker">تعريف</span>
  <h1 style="font-family:Ruqaa;font-size:54px;line-height:1.2;margin:12px 0 20px">عن دولة التلاوة</h1>
  <div class="two">
    <div>
      <p style="font-size:17px;line-height:1.9">«دولة التلاوة» مسابقة قرآنية تنتجها وزارة الأوقاف المصرية بالتعاون مع الشركة المتحدة للخدمات الإعلامية، وتهدف إلى اكتشاف المواهب القرآنية الشابة ورعايتها، وإحياء المدرسة المصرية الأصيلة في تلاوة القرآن الكريم وترتيله وتجويده، وتعزيز ارتباط الأجيال الجديدة بكتاب الله.</p>
      <p style="font-size:17px;line-height:1.9;margin-top:16px">تُعرض الحلقات على قنوات الحياة وCBC والناس ومصر قرآن كريم، وعلى منصة WATCH IT، وتُتاح الحلقات الكاملة والتلاوات على القناة الرسمية للبرنامج على يوتيوب.</p>
      <div class="nextband" style="margin-top:28px;border-radius:4px"><div class="wrap" style="padding:18px 22px"><div class="lead"><span class="pulse"></span><div><b>الجمعة والسبت · ٩:٠٠ مساءً</b><br><span>موعد العرض الأسبوعي</span></div></div><div class="chan">{chans}</div></div></div>
    </div>
    <div class="side">
      <div class="score"><div class="r"><div><b>جهة الإنتاج</b><span>وزارة الأوقاف المصرية · المتحدة للخدمات الإعلامية</span></div><div></div></div>
      <div class="r"><div><b>إنتاج فني</b><span>United Studios</span></div><div></div></div>
      <div class="r"><div><b>تقديم</b><span>آية عبد الرحمن</span></div><div></div></div>
      <div class="r"><div><b>إخراج</b><span>محمد عاطف</span></div><div></div></div>
      <div class="r"><div><b>لجنة التحكيم</b><span>{' · '.join(JUDGES)}</span></div><div></div></div></div>
    </div>
  </div>
  <div class="sec-head" id="s1" style="margin-top:56px"><div class="l"><span class="kicker">الموسم الأول</span><h2>٢٠٢٥/٢٠٢٦</h2></div></div>
  <div class="two">
    <div><p style="font-size:17px;line-height:1.9">انطلق الموسم الأول في ١٤ نوفمبر ٢٠٢٥ واستمر ٢٧ حلقة، وفيه تنافس المتسابقون في فرعي الترتيل والتجويد أمام لجنة التحكيم، على جائزة مليون جنيه لكل فائز أول، مع تسجيل المصحف كاملًا بصوت الفائزين وإذاعته عبر قناة مصر قرآن كريم.</p></div>
    <div id="winners"><div class="score">
      <div class="r"><div><b>أشرف سيف</b><span>المركز الأول — فرع الترتيل</span></div><div>١</div></div>
      <div class="r"><div><b>محمد كامل</b><span>المركز الأول — فرع التجويد</span></div><div>١</div></div>
      <div class="r"><div><b>عمر علي عوض</b><span>جائزة الجمهور</span></div><div>★</div></div>
    </div></div>
  </div>
</div></section>"""
    return head("عن البرنامج — دولة التلاوة",
                "عن برنامج دولة التلاوة: جهة الإنتاج والعرض ولجنة التحكيم، وملخص الموسم الأول وفائزيه.") + body + FOOT

# ---------------------------------------------------------------- البحث
def build_search():
    items = []
    for n in range(1,33):
        c = CONTESTANTS.get(n, {})
        items.append(dict(t="متسابق", n=num_name(n), u=f"contestant-{n}.html",
                          d=(c.get("gov") or "الموسم الثاني") + (f" · الحلقة {ar(c['ep'])}" if c.get("ep") else ""),
                          q=" ".join([num_name(n), "متسابق", c.get("gov",""), "الموسم الثاني"])))
    for o in S1:
        nm = s1_short(o["name"])
        items.append(dict(t="متسابق", n=nm, u=f's1-contestant-{o["n"]}.html',
                          d="الموسم الأول · " + S1_STAGE[o["stage"]],
                          q=" ".join([nm, o["name"], "متسابق", "الموسم الأول", S1_STAGE[o["stage"]]])))
    for e in EPISODES:
        n,day,date,vid,note = e
        items.append(dict(t="حلقة", n=f"الحلقة {ar(n)}", u=f"episode-{n}.html", d=f"{day} {date}",
                          q=f"الحلقة {ar(n)} {date} {note or ''} الموسم الثاني"))
    for v,t,cn in CLIPS:
        items.append(dict(t="تلاوة", n=t, u=clip_slug(v)+".html",
                          d=num_name(cn) if cn else "من قناة البرنامج", q=t + " " + (num_name(cn) if cn else "")))
    data = json.dumps(items, ensure_ascii=False)
    body = f"""{crumb(["الرئيسية","البحث"])}
<section class="sec"><div class="wrap">
  <span class="kicker">الموسمان الأول والثاني</span>
  <h1 style="font-family:Ruqaa;font-size:52px;line-height:1.2;margin:12px 0 6px">البحث</h1>
  <p class="dim" style="font-family:Kufi;font-size:12.5px">ابحث في المتسابقين والحلقات والتلاوات.</p>
  <div class="searchbox"><input id="q" type="search" placeholder="اكتب اسم متسابق أو رقم حلقة أو عنوان تلاوة…" autocomplete="off"><span class="go">بحث</span></div>
  <div class="chips" id="filters">
    <button class="chip2 on" data-f="الكل">الكل</button>
    <button class="chip2" data-f="متسابق">المتسابقون</button>
    <button class="chip2" data-f="حلقة">الحلقات</button>
    <button class="chip2" data-f="تلاوة">التلاوات</button>
  </div>
  <div class="resline"><h3>النتائج</h3><span id="cnt"></span></div>
  <div id="out"></div>
</div></section>
<script>const IDX={data};</script>
<script src="search.js"></script>"""
    return head("البحث — دولة التلاوة",
                "ابحث في متسابقي وحلقات وتلاوات دولة التلاوة في الموسمين الأول والثاني.") + body + FOOT

SEARCH_JS = """(function(){
  var q=document.getElementById('q'),out=document.getElementById('out'),cnt=document.getElementById('cnt'),f='الكل';
  function esc(s){return s.replace(/[&<>"]/g,function(c){return({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]})}
  function norm(s){return (s||'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[\\u064B-\\u0652]/g,'').toLowerCase()}
  function fromUrl(){var m=/[?&]q=([^&]*)/.exec(location.search);return m?decodeURIComponent(m[1].replace(/\\+/g,' ')):''}
  function toUrl(){try{var v=q.value.trim();history.replaceState(null,'',location.pathname+(v?'?q='+encodeURIComponent(v):''))}catch(e){}}
  function run(){
    var t=norm(q.value.trim()), list=IDX.filter(function(i){
      if(f!=='الكل' && i.t!==f) return false;
      if(!t) return true;
      return norm(i.n).indexOf(t)>-1 || norm(i.q).indexOf(t)>-1 || norm(i.d).indexOf(t)>-1;
    });
    cnt.textContent=list.length?list.length+' نتيجة':'لا نتائج';
    out.innerHTML=list.map(function(i){
      return '<a class="rescard" style="grid-template-columns:1fr auto" href="'+i.u+'"><div><h4>'+esc(i.n)+'</h4><p>'+esc(i.d)+'</p></div><span class="kind">'+esc(i.t)+'</span></a>';
    }).join('') || '<p class="dim" style="font-family:Kufi;font-size:12.5px">لم نجد نتائج مطابقة. جرّب اسم متسابق أو رقم حلقة.</p>';
  }
  q.addEventListener('input',function(){toUrl();run()});
  document.querySelectorAll('#filters .chip2').forEach(function(b){
    b.addEventListener('click',function(){
      document.querySelectorAll('#filters .chip2').forEach(function(x){x.classList.remove('on')});
      b.classList.add('on'); f=b.getAttribute('data-f'); run();
    });
  });
  var init=fromUrl(); if(init){q.value=init;}
  run();
})();
"""

# ---------------------------------------------------------------- الكتابة
V = "8"
NAVITEMS = [("index.html","الرئيسية"),("episodes.html","الحلقات"),("contestants.html","المتسابقون"),
            ("season-1.html","الموسم الأول"),("tilawat.html","التلاوات"),("about.html","عن البرنامج")]

def nav_links(path):
    if path.startswith("s1-"): cur = "season-1.html"
    elif path.startswith("contestant-"): cur = "contestants.html"
    elif path.startswith("episode-"): cur = "episodes.html"
    else: cur = path
    out = []
    for href, label in NAVITEMS:
        cls = ' class="on" aria-current="page"' if href == cur else ''
        out.append(f'<a{cls} href="{href}">{label}</a>')
    return "".join(out)

def finalize(h, path):
    h = h.replace("@@NAV@@", nav_links(path))
    h = h.replace("<!--OGURL-->", path)
    h = h.replace('<img src="img/logo-dark.png"', '<img fetchpriority="high" src="img/logo-dark.png"')
    h = h.replace('<img src="img/hero-icon.png"', '<img fetchpriority="high" src="img/hero-icon.png"')
    h = re.sub(r'<img (?![^>]*loading=)', '<img loading="lazy" decoding="async" ', h)
    h = re.sub(r'(src|href)="((?:img|fonts)/[^"?]+)"', lambda m: '%s="%s?v=%s"' % (m.group(1), m.group(2), V), h)
    h = re.sub(r"(url\(')((?:img)/[^'?)]+)(')", lambda m: m.group(1)+m.group(2)+'?v='+V+m.group(3), h)
    for f in ('style.css','responsive.css','theme.css'):
        h = h.replace('href="%s"'%f, 'href="%s?v=%s"'%(f,V))
    h = h.replace('src="search.js"','src="search.js?v=%s"'%V)
    return h

def w(path, s):
    open(path, "w", encoding="utf-8").write(finalize(s, path))

w("index.html", build_index())
w("episodes.html", build_episodes())
for e in EPISODES: w(f"episode-{e[0]}.html", build_episode(e[0]))
w("contestants.html", build_contestants())
for n in range(1,33): w(f"contestant-{n}.html", build_contestant(n))
w("tilawat.html", build_tilawat())
for v,t,cn in CLIPS: w(clip_slug(v)+".html", build_tilawa(v,t,cn))
w("about.html", build_about())
w("search.html", build_search())
w("search.js", SEARCH_JS)
print("pages:", len(EPISODES)+32+len(CLIPS)+6)

def s1_pic(o, cls="arch"):
    if o.get("photo"):
        return f'<div class="{cls}"><div><img src="img/s1/{o["n"]:02d}.jpg" alt="{html.escape(s1_short(o["name"]))}" loading="lazy"></div></div>'
    return ('<div class="arch" style="display:flex;align-items:center;justify-content:center;'
            'background:linear-gradient(160deg,#0E3B2E,#08251C)">'
            '<span style="color:#C9A227;font-family:Kufi;font-size:12px;text-align:center;line-height:2">الصورة<br>قيد الإضافة</span></div>')

def s1_card(o):
    tag = S1_STAGE[o["stage"]]
    sc = f'أعلى درجة {ar(o["best"])}' if o.get("best") else "—"
    return (f'<a class="pcard" href="s1-contestant-{o["n"]}.html">{s1_pic(o)}'
            f'<h4>{html.escape(s1_short(o["name"]))}</h4>'
            f'<div class="gov">{html.escape(tag)}</div><div class="n">{sc}</div></a>')

def build_season1():
    cards = "".join(s1_card(o) for o in S1)
    body = f"""{crumb(["الرئيسية","الموسم الأول"])}
<section class="sec"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">٢٠٢٥ — ٢٠٢٦</span><h1>متسابقو الموسم الأول</h1></div>
  <span class="dim" style="font-family:Kufi;font-size:12px">٣٢ متسابقًا · ٢٧ حلقة · ٦ مراحل</span></div>
  <p class="lede" style="max-width:820px;margin:0 0 26px">انطلق الموسم الأول في ١٤ نوفمبر ٢٠٢٥، وتنافس فيه ٣٢ متسابقًا على ست مراحل حتى الحلقة النهائية في ليلة ٢٧ رمضان. الصفحة تعرض كل متسابق والمرحلة التي وصل إليها وأعلى درجة حصل عليها.</p>
  <div class="people">{cards}</div>
  <p class="dim" style="margin-top:26px;font-family:Kufi;font-size:11.5px">الأسماء والدرجات من جدول تصفيات المسابقة المنشور على ويكيبيديا العربية نقلًا عن حلقات البرنامج. الصور من كارت الحلقة الثالثة الذي نشرته الصفحة الرسمية للبرنامج، ومن صور المتسابقين المنشورة على منصة وزارة الأوقاف. الصور غير المتاحة بعد معلَّمة بوضوح.</p>
</div></section>"""
    return head("الموسم الأول — دولة التلاوة",
                "متسابقو الموسم الأول من دولة التلاوة: المرحلة التي وصل إليها كل متسابق وأعلى درجة حصل عليها.") + body + FOOT

def build_s1_contestant(o):
    n = o["n"]
    name = s1_short(o["name"])
    chips = [f'<span class="chip2 gold">{html.escape(S1_STAGE[o["stage"]])}</span>']
    if o.get("best"): chips.append(f'<span class="chip2">أعلى درجة {ar(o["best"])}</span>')
    if o.get("best_ep"): chips.append(f'<span class="chip2">الحلقة {ar(o["best_ep"])}</span>')
    if o.get("final"): chips.append('<span class="chip2 ok">بلغ الحلقة النهائية</span>')
    if o.get("gold"): chips.append('<span class="chip2">حلقة الغصن الذهبي</span>')
    facts = ""
    if o.get("best"):
        facts = (f'<div class="facts"><div><b>{ar(o["best"])}</b><span>أعلى درجة في حلقة</span></div>'
                 f'<div><b>{ar(o["best_ep"])}</b><span>الحلقة</span></div>'
                 f'<div><b>{ar(o["stage"])}</b><span>المرحلة</span></div></div>')
    eps = " · ".join(ar(e) for e in sorted(o.get("eps", []), key=lambda x: int(str(x).split("-")[0])))
    others = "".join(s1_card(S1[i]) for i in [((n+3)%32),((n+8)%32),((n+15)%32),((n+21)%32)])
    body = f"""{crumb(["الرئيسية","الموسم الأول",name])}
<section class="sec"><div class="wrap"><div class="profile">
  <div class="portrait"><span class="no">موسم ٢٠٢٥ — المتسابق {ar(n)}</span>{s1_pic(o,"frame")}</div>
  <div>
    <span class="kicker">الموسم الأول · دولة التلاوة</span>
    <h1>{html.escape(name)}</h1>
    <div class="chips">{''.join(chips)}</div>
    {facts}
    <p style="font-size:16.5px;color:#3E3420">من متسابقي الموسم الأول، ووصل إلى {html.escape(S1_STAGE[o["stage"]])}.{f' الحلقات التي ظهر فيها: {eps}.' if eps else ''}</p>
    <p style="font-size:13px;color:#6B5B3E">المصدر: جدول تصفيات المسابقة على ويكيبيديا العربية، نقلًا عن حلقات البرنامج.</p>
  </div>
</div>
<div class="sec-head" style="margin-top:44px"><div class="l"><span class="kicker">الموسم الأول</span><h2>متسابقون آخرون</h2></div><a class="more" href="season-1.html">كل المتسابقين</a></div>
<div class="people">{others}</div>
</div></section>"""
    return head(f"{name} — الموسم الأول — دولة التلاوة",
                f"{name} — من متسابقي الموسم الأول لدولة التلاوة: المرحلة وأعلى درجة والحلقات التي ظهر فيها.") + body + FOOT

w("season-1.html", build_season1())
for o in S1: w(f's1-contestant-{o["n"]}.html', build_s1_contestant(o))
print("s1 pages:", 33)
