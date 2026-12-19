# -*- coding: utf-8 -*-
"""يولّد صفحة التصويت vote.html بنفس هوية الموقع."""
import json, ast, re, html

S2 = None
src = open("build.py", encoding="utf-8").read()
i = src.find('"إبراهيم الكحلاوي"')
j = src.rfind("[", 0, i); k = src.find("]", i)
S2 = ast.literal_eval(src[j:k + 1])
S1J = json.load(open("s1.json", encoding="utf-8"))
S1 = [x["name"] for x in S1J]

AR = "٠١٢٣٤٥٦٧٨٩"
def ar(n):
    return "".join(AR[int(c)] for c in str(n))

def card(n, name, season, photo=True):
    img = f"img/portraits/{n:02d}.jpg" if season == 2 else f"img/s1/{n:02d}.jpg"
    if photo:
        arch = f'<span class="arch"><div><img src="{img}" alt="{html.escape(name)}" loading="lazy"></div></span>'
    else:
        arch = '<span class="arch nostill"><div class="ph-no">الصورة<br>قيد الإضافة</div></span>'
    return (f'<button class="vcard" data-n="{n}" data-season="{season}" data-name="{html.escape(name)}">'
            f'{arch}'
            f'<span class="vmeta"><b>{html.escape(name)}</b>'
            f'<i>رقم {ar(n)} في كشف المتسابقين</i></span>'
            f'<span class="vtick">اختيار</span></button>')

cards2 = "".join(card(n, nm, 2) for n, nm in enumerate(S2, 1))
cards1 = "".join(card(n, nm, 1, bool(S1J[n-1].get("photo"))) for n, nm in enumerate(S1, 1))

HEAD = open("_vote_head.html", encoding="utf-8").read()
BODY = f"""
<div class="topbar"><div class="wrap">
  <div><span class="badge">الموقع الرسمي لبرنامج دولة التلاوة</span><span class="dot">·</span>جائزة الجمهور</div>
  <div>وزارة الأوقاف المصرية<span class="dot">·</span>الشركة المتحدة للخدمات الإعلامية</div>
</div></div>
<header class="site"><div class="wrap">
  <a class="brand" href="index.html">
    <span class="logo-plate"><img src="img/logo.png" alt="دولة التلاوة" width="100" height="59"></span>
    <span><strong class="brandline">الموقع الرسمي</strong><small>وزارة الأوقاف المصرية · المتحدة للخدمات الإعلامية</small></span>
  </a>
  <nav class="main">
    <a href="index.html">الرئيسية</a>
    <a href="episodes.html">الحلقات</a>
    <a href="contestants.html">المتسابقون</a>
    <a href="season-1.html">الموسم الأول</a>
    <a href="vote.html" class="on">التصويت</a>
    <a href="about.html">عن البرنامج</a>
  </nav>
  <a class="searchpill" href="search.html">ابحث في الموقع</a>
</div></header>
<div class="crumb"><div class="wrap"><span>الرئيسية</span><s>/</s><b>التصويت</b></div></div>

<section class="vhero"><div class="wrap">
  <span class="kicker">جائزة الجمهور</span>
  <h1>صوّت لصوتك المفضّل</h1>
  <p>اختر أحد المتأهلين من كشف المتسابقين، وأكمل بياناتك، ويُحسب صوتك مرة واحدة. صوتك يحدد من يفوز بجائزة الجمهور.</p>
  <div class="vstats">
    <span><b>٣٢</b>متأهلاً في الموسم الثاني</span>
    <span><b>١</b>صوت واحد لكل مستخدم</span>
    <span><b>٣</b>خطوات: اختر، أكمل بياناتك، أكّد</span>
  </div>
</div></section>

<section class="sec vote"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">قائمة التصويت</span><h2>اختر المتسابق</h2></div>
    <div class="chips"><button class="chip on" data-season="2">الموسم الثاني <em>٣٢</em></button><button class="chip" data-season="1">الموسم الأول <em>٣٢</em></button></div>
  </div>
  <div class="vgrid" id="g2">{cards2}</div>
  <div class="vgrid hide" id="g1">{cards1}</div>
  <p class="dim vnote">الصور من الكشف الرسمي للمتسابقين ومن بطاقات الحلقات الرسمية. التصويت على الموسم الثاني هو التصويت الجاري؛ الموسم الأول معروض للتصويت عليه ضمن جائزة الجمهور.</p>
</div></section>

<section class="sec"><div class="wrap">
  <div class="sec-head"><div class="l"><span class="kicker">كيف يعمل التصويت</span><h2>ثلاث خطوات</h2></div></div>
  <div class="steps">
    <div class="step"><span>١</span><h4>اختر المتسابق</h4><p>من قائمة المتأهلين الـ٣٢ في الموسم الثاني.</p></div>
    <div class="step"><span>٢</span><h4>أكمل بياناتك</h4><p>الاسم الثلاثي والبريد الإلكتروني ورقم الهاتف المحمول.</p></div>
    <div class="step"><span>٣</span><h4>أكّد التصويت</h4><p>يصلك كود تحقق، وبعد إدخاله يُحسب صوتك نهائياً.</p></div>
  </div>
</div></section>

<div class="vbar" id="vbar">
  <div class="wrap">
    <div class="vpick"><span class="vwho" id="vwho">لم تختر متسابقاً بعد</span><small>صوت واحد فقط لكل مستخدم</small></div>
    <button class="btn gold" id="vgo" disabled>متابعة التصويت</button>
  </div>
</div>

<div class="modal" id="modal" hidden>
  <div class="sheet">
    <button class="x" id="vclose" aria-label="إغلاق">×</button>
    <div class="mhead"><span class="arch sm"><div><img id="mimg" src="" alt=""></div></span>
      <div><span class="kicker">تأكيد التصويت</span><h3 id="mname">—</h3><small id="mnum">—</small></div></div>
    <p class="dim">لا يمكنك التراجع عن التصويت بعد التأكيد.</p>
    <form id="vform">
      <label>الاسم الثلاثي<input type="text" id="fname" placeholder="أدخل الاسم الثلاثي" required></label>
      <label>البريد الإلكتروني<input type="email" id="femail" placeholder="أدخل بريدك الإلكتروني" required></label>
      <label>رقم الهاتف المحمول<input type="tel" id="fphone" placeholder="أدخل رقم الهاتف المحمول" required></label>
      <div class="vcode"><label>كود التحقق<input type="text" id="fcode" inputmode="numeric" placeholder="أدخل الكود المكوّن من ٦ أرقام" maxlength="6" required></label><button type="button" class="btn ghost" id="fsend">أرسل الكود</button></div>
      <p class="dim tiny">يُرسل الكود إلى رقم هاتفك للتأكد من أن كل شخص يصوّت مرة واحدة.</p>
      <button class="btn gold wide" type="submit">تأكيد التصويت</button>
    </form>
  </div>
</div>

<div class="modal done" id="done" hidden>
  <div class="sheet center">
    <div class="okmark">✓</div>
    <h3>شكراً لتصويتك</h3>
    <p id="donetxt">تم تسجيل صوتك.</p>
    <p class="dim tiny">صوتك يساهم في دعم الموهبة والتميز.</p>
    <button class="btn gold" id="dclose">العودة للقائمة</button>
  </div>
</div>

<footer class="site"><div class="wrap">
  <div>
    <span class="logo-plate foot"><img src="img/logo.png" alt="دولة التلاوة" width="132" height="78"></span>
    <h5>دولة التلاوة</h5>
    <p>الموقع الرسمي لبرنامج «دولة التلاوة» الذي تنتجه وزارة الأوقاف المصرية بالتعاون مع الشركة المتحدة للخدمات الإعلامية، لاكتشاف المواهب القرآنية الشابة وإحياء المدرسة المصرية في الترتيل والتجويد.</p>
  </div>
  <div><h5>روابط سريعة</h5>
    <p><a href="index.html">الرئيسية</a><br><a href="contestants.html">المتسابقون</a><br><a href="episodes.html">الحلقات</a><br><a href="season-1.html">الموسم الأول</a><br><a href="vote.html">التصويت</a></p>
  </div>
  <div><h5>عن البرنامج</h5><p>موسم ثانٍ انطلق في ١٣ نوفمبر ٢٠٢٦، ويُعرض الجمعة والسبت في التاسعة مساءً.</p></div>
</div></footer>
"""

page = HEAD.replace("<!--BODY-->", BODY)
open("vote.html", "w", encoding="utf-8").write(page)
print("vote.html", len(page))
