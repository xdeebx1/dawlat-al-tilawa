(function(){
  var q=document.getElementById('q'),out=document.getElementById('out'),cnt=document.getElementById('cnt'),f='الكل';
  function esc(s){return s.replace(/[&<>"]/g,function(c){return({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]})}
  function norm(s){return (s||'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/[\u064B-\u0652]/g,'').toLowerCase()}
  function run(){
    var t=norm(q.value.trim()), list=IDX.filter(function(i){
      if(f!=='الكل' && i.t!==f) return false;
      if(!t) return true;
      return norm(i.n).indexOf(t)>-1 || norm(i.q).indexOf(t)>-1 || norm(i.d).indexOf(t)>-1;
    });
    cnt.textContent=list.length?list.length+' نتيجة':'لا نتائج';
    out.innerHTML=list.slice(0,40).map(function(i){
      return '<a class="rescard" style="grid-template-columns:1fr auto" href="'+i.u+'"><div><h4>'+esc(i.n)+'</h4><p>'+esc(i.d)+'</p></div><span class="kind">'+esc(i.t)+'</span></a>';
    }).join('') || '<p class="dim" style="font-family:Kufi;font-size:12.5px">لم نجد نتائج مطابقة. جرّب اسم متسابق أو رقم حلقة.</p>';
  }
  q.addEventListener('input',run);
  document.querySelectorAll('#filters .chip2').forEach(function(b){
    b.addEventListener('click',function(){
      document.querySelectorAll('#filters .chip2').forEach(function(x){x.classList.remove('on')});
      b.classList.add('on'); f=b.getAttribute('data-f'); run();
    });
  });
  run();
})();
