/* تصويت — واجهة تجريبية: الحفظ في المتصفح فقط حتى يُربط بالخادم */
(function () {
  var picked = null, season = 2;
  var KEY = 'dt_vote_done';

  function q(s, r) { return (r || document).querySelector(s); }
  function qa(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  var g2 = q('#g2'), g1 = q('#g1');
  var who = q('#vwho'), go = q('#vgo'), bar = q('#vbar');
  var modal = q('#modal'), done = q('#done');

  qa('.chip').forEach(function (c) {
    c.addEventListener('click', function () {
      season = +c.dataset.season;
      qa('.chip').forEach(function (x) { x.classList.toggle('on', x === c); });
      g2.classList.toggle('hide', season !== 2);
      g1.classList.toggle('hide', season !== 1);
      clear();
    });
  });

  function clear() {
    picked = null;
    qa('.vcard').forEach(function (c) { c.classList.remove('sel'); });
    who.textContent = 'لم تختر متسابقاً بعد';
    go.disabled = true;
  }

  qa('.vcard').forEach(function (c) {
    c.addEventListener('click', function () {
      qa('.vcard').forEach(function (x) { x.classList.remove('sel'); });
      c.classList.add('sel');
      var im = q('img', c);
      picked = { n: c.dataset.n, name: c.dataset.name, img: im ? im.getAttribute('src') : '' };
      who.textContent = 'اخترت: ' + picked.name;
      go.disabled = false;
    });
  });

  go.addEventListener('click', function () {
    if (!picked) return;
    if (localStorage.getItem(KEY)) { alert('تم تسجيل تصويتك مسبقاً من هذا المتصفح.'); return; }
    q('#mimg').src = picked.img;
    q('#mname').textContent = picked.name;
    q('#mnum').textContent = 'رقم ' + picked.n + ' في كشف المتسابقين';
    modal.hidden = false;
  });

  q('#vclose').addEventListener('click', function () { modal.hidden = true; });

  q('#fsend').addEventListener('click', function () {
    var phone = q('#fphone').value.trim();
    if (phone.length < 8) { alert('أدخل رقم الهاتف المحمول أولاً.'); return; }
    this.textContent = 'تم الإرسال';
    this.disabled = true;
  });

  q('#vform').addEventListener('submit', function (e) {
    e.preventDefault();
    var code = q('#fcode').value.trim();
    if (code.length !== 6) { alert('أدخل كود التحقق المكوّن من ٦ أرقام.'); return; }
    localStorage.setItem(KEY, picked.n + '|' + picked.name);
    modal.hidden = true;
    q('#donetxt').textContent = 'لقد صوت لـ ' + picked.name + '.';
    done.hidden = false;
  });

  q('#dclose').addEventListener('click', function () { done.hidden = true; clear(); });
})();
