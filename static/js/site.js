(function(){
  var C = window.FW_CONFIG || {};
  // Menu mobile
  var mb = document.querySelector('.menu-btn'), mn = document.getElementById('mnav');
  function setM(o){ if (!mn) return; mn.classList.toggle('open', o); mb.setAttribute('aria-expanded', o ? 'true' : 'false'); }
  if (mb && mn) {
    mb.addEventListener('click', function(e){ e.stopPropagation(); setM(!mn.classList.contains('open')); });
    document.addEventListener('click', function(e){ if (mn.classList.contains('open') && !mn.contains(e.target)) setM(false); });
  }
  // Menu "Áreas de atuação": abre ao passar o mouse (CSS) e também com clique
  var dd = document.querySelector('.nav .dd');
  if (dd) {
    var b = dd.querySelector('button');
    b.addEventListener('click', function(e){ e.stopPropagation(); var o = dd.classList.toggle('open'); b.setAttribute('aria-expanded', o ? 'true' : 'false'); });
    document.addEventListener('click', function(e){ if (!dd.contains(e.target)) { dd.classList.remove('open'); b.setAttribute('aria-expanded','false'); } });
    document.addEventListener('keydown', function(e){ if (e.key === 'Escape') { dd.classList.remove('open'); setM(false); } });
  }

  // Vídeo leve do YouTube: só carrega o player ao clicar
  document.querySelectorAll('.video[data-yt]').forEach(function(v){
    v.addEventListener('click', function(){
      var id = v.getAttribute('data-yt');
      v.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0" title="Vídeo" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';
    }, {once:true});
  });

  // Busca no site
  var idx = null;
  function norm(s){ return (s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,''); }
  [['busca','busca-res'],['busca-art','busca-art-res']].forEach(function(pair){
  var inp = document.getElementById(pair[0]), out = document.getElementById(pair[1]);
  var only = inp && inp.getAttribute('data-only');
  if (inp && out) {
    inp.addEventListener('focus', function(){ if (!idx) fetch('/busca.json').then(function(r){return r.json()}).then(function(j){ idx = j; }); });
    inp.addEventListener('input', function(){
      var q = norm(inp.value).trim(); out.innerHTML = '';
      if (!idx || q.length < 3) return;
      var terms = q.split(/\s+/);
      var res = idx.filter(function(p){ return !only || p.c === only; }).map(function(p){
        var hay = norm(p.t + ' ' + p.d + ' ' + p.k), sc = 0;
        terms.forEach(function(t){ if (hay.indexOf(t) > -1) sc += (norm(p.t).indexOf(t) > -1 ? 3 : 1); });
        return {p:p, s:sc};
      }).filter(function(x){ return x.s > 0; }).sort(function(a,b){ return b.s - a.s; }).slice(0,6);
      res.forEach(function(x){
        var li = document.createElement('li'), a = document.createElement('a');
        a.href = x.p.u; a.innerHTML = '<em class="tipo"></em><strong></strong><span></span>';
        a.children[0].textContent = x.p.c || ''; a.children[1].textContent = x.p.t; a.children[2].textContent = x.p.d;
        li.appendChild(a); out.appendChild(li);
      });
    });
  }
  });

  // Carrossel de artigos na página inicial
  document.querySelectorAll('[data-slider]').forEach(function(sl){
    var tr = sl.querySelector('.slider-track');
    function step(d){ var c = tr.querySelector('.media-card'); var w = c ? c.getBoundingClientRect().width + 18 : 300; tr.scrollBy({left: d * w, behavior: 'smooth'}); }
    var p = sl.querySelector('.sl-prev'), n = sl.querySelector('.sl-next');
    if (p) p.addEventListener('click', function(){ step(-1); });
    if (n) n.addEventListener('click', function(){ step(1); });
  });

  // Consentimento de cookies e medição (só carrega após aceite)
  var KEY = 'fw_consent', ck = document.getElementById('cookie');
  function get(){ try { return localStorage.getItem(KEY); } catch(e){ return null; } }
  function set(v){ try { localStorage.setItem(KEY, v); } catch(e){} }
  function loadTracking(){
    if (C.ga4) {
      var s = document.createElement('script'); s.async = true;
      s.src = 'https://www.googletagmanager.com/gtag/js?id=' + C.ga4; document.head.appendChild(s);
      window.dataLayer = window.dataLayer || [];
      window.gtag = function(){ dataLayer.push(arguments); };
      gtag('js', new Date()); gtag('config', C.ga4);
      if (C.gads) gtag('config', C.gads);
    }
    if (C.metaPixel) {
      !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
      fbq('init', C.metaPixel); fbq('track', 'PageView');
    }
  }
  var hasTracking = !!(C.ga4 || C.metaPixel);
  if (hasTracking) {
    var st = get();
    if (st === 'yes') loadTracking();
    else if (st !== 'no' && ck) ck.classList.add('show');
    if (ck) {
      ck.querySelector('.ok').addEventListener('click', function(){ set('yes'); ck.classList.remove('show'); loadTracking(); });
      ck.querySelector('.no').addEventListener('click', function(){ set('no'); ck.classList.remove('show'); });
    }
  }

  // Cada clique no WhatsApp vira conversão, com a página e o tema de origem
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[data-wa]');
    if (!a) return;
    var tema = a.getAttribute('data-wa'), local = a.getAttribute('data-pos') || '';
    if (window.gtag) {
      gtag('event', 'whatsapp_click', {tema: tema, posicao: local, pagina: location.pathname});
      if (C.gads && C.gadsLabel) gtag('event', 'conversion', {send_to: C.gads + '/' + C.gadsLabel});
    }
    if (window.fbq) fbq('track', 'Contact', {content_name: tema});
  });
})();
