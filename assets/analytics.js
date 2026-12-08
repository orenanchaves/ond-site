/* OND, GA4 + consentimento (LGPD), componente único pro site todo.
   - Consent Mode v2: analytics/ads NEGADOS por padrão; só liberam ao aceitar.
   - Carrega o GA4 só se a página ainda não carregou (a agencias já carrega no <head>).
   - Injeta um banner de cookies discreto; a escolha fica no localStorage e vale
     pra todas as páginas (mesmo domínio).
   Incluir com: <script src="/assets/analytics.js" defer></script> */
(function(){
  if(window.__ondAnalytics) return; window.__ondAnalytics = true;
  var GA_ID = 'G-EC1FKH0HES';           // mesma propriedade do backend
  var KEY = 'ond_consent';               // 'granted' | 'denied'

  window.dataLayer = window.dataLayer || [];
  function gtag(){ dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;

  var stored = null;
  try { stored = localStorage.getItem(KEY); } catch(_){}

  /* Consent Mode: padrão negado (precisa vir ANTES do config nesta página) */
  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
    analytics_storage: 'denied', wait_for_update: 500
  });
  if(stored === 'granted') grant();

  /* Carrega o GA4 só se ninguém já carregou nesta página (evita init duplo na agencias) */
  if(!document.querySelector('script[src*="googletagmanager.com/gtag/js"]')){
    var s = document.createElement('script');
    s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', GA_ID);
  }

  function grant(){
    gtag('consent', 'update', {
      ad_storage: 'granted', ad_user_data: 'granted',
      ad_personalization: 'granted', analytics_storage: 'granted'
    });
  }
  function save(v){ try{ localStorage.setItem(KEY, v); }catch(_){} }

  /* whatsapp_click em todo link pro WhatsApp de venda (Renan Rodrigues e Renan Chaves).
     Fica de fora a LP B2B (agencias/hoteis) e os links do OND vAI, que já têm evento próprio.
     Destino vem de data-wa-destino ou data-wa (botões .wa-btn das vitrines); página, de data-wa-pagina. */
  var B2B = /\/(agencias|hoteis)/.test(location.pathname);
  document.addEventListener('click', function(e){
    if(B2B) return;
    var a = e.target.closest && e.target.closest('a[href*="wa.me/5511943615412"], a[href*="wa.me/5511953353347"]');
    if(!a || a.hasAttribute('data-vai-wa') || a.classList.contains('dc-cta') || a.classList.contains('vh-btn')) return;
    gtag('event', 'whatsapp_click', {
      destino: a.getAttribute('data-wa-destino') || a.getAttribute('data-wa') || 'contato',
      pagina: a.getAttribute('data-wa-pagina') || location.pathname
    });
  }, true);

  /* já escolheu antes -> não mostra banner */
  if(stored === 'granted' || stored === 'denied') return;

  /* ── banner ── */
  var css = ''
  + '.ond-ck{position:fixed;left:16px;right:16px;bottom:16px;z-index:100050;max-width:560px;margin:0 auto;'
    + 'background:var(--surface,#16161f);color:var(--text,#f0eeff);border:1px solid var(--border,#2a2a3a);'
    + 'border-radius:16px;padding:16px 18px;box-shadow:0 16px 48px rgba(0,0,0,.5);'
    + 'display:flex;align-items:center;gap:14px;flex-wrap:wrap;font-family:inherit;'
    + 'transform:translateY(140%);transition:transform .35s cubic-bezier(.34,1.56,.64,1)}'
  + '.ond-ck.on{transform:translateY(0)}'
  + '.ond-ck-txt{flex:1;min-width:200px;font-size:.82rem;line-height:1.55;color:var(--muted,#9a97b5)}'
  + '.ond-ck-txt b{color:var(--text,#f0eeff);font-weight:700}'
  + '.ond-ck-btns{display:flex;gap:8px;flex-shrink:0}'
  + '.ond-ck-btn{border:none;cursor:pointer;font-family:inherit;font-size:.82rem;font-weight:700;'
    + 'padding:9px 16px;border-radius:50px;transition:transform .15s,background .2s,border-color .2s}'
  + '.ond-ck-btn:hover{transform:translateY(-1px)}'
  + '.ond-ck-no{background:none;color:var(--muted,#9a97b5);border:1px solid var(--border,#2a2a3a)}'
  + '.ond-ck-no:hover{color:var(--text,#f0eeff);border-color:var(--muted,#9a97b5)}'
  + '.ond-ck-yes{background:var(--ond-color-primary,#7f11f4);color:#fff}'
  + '@media(max-width:520px){.ond-ck{flex-direction:column;align-items:stretch}.ond-ck-btns{justify-content:flex-end}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  // o aviso fala o idioma da pagina; sem isso o visitante de /en/ via o texto em pt
  var CK = {
    pt: {t:'Usamos cookies pra entender como o site é usado e melhorar sua experiência. Você decide. <b>Sem cookies de análise até você aceitar.</b>',
         n:'Só o essencial', y:'Aceitar', a:'Aviso de cookies'},
    en: {t:'We use cookies to understand how the site is used and to improve your experience. You decide. <b>No analytics cookies until you accept.</b>',
         n:'Essential only', y:'Accept', a:'Cookie notice'},
    es: {t:'Usamos cookies para entender cómo se usa el sitio y mejorar tu experiencia. Tú decides. <b>Sin cookies de análisis hasta que aceptes.</b>',
         n:'Solo lo esencial', y:'Aceptar', a:'Aviso de cookies'},
    fr: {t:'Nous utilisons des cookies pour comprendre comment le site est utilisé et améliorer votre expérience. Vous décidez. <b>Aucun cookie d’analyse avant votre accord.</b>',
         n:'Essentiels uniquement', y:'Accepter', a:'Avis relatif aux cookies'},
    it: {t:'Usiamo i cookie per capire come viene usato il sito e migliorare la tua esperienza. Decidi tu. <b>Nessun cookie di analisi finché non accetti.</b>',
         n:'Solo essenziali', y:'Accetta', a:'Avviso sui cookie'}
  };
  var ck = CK[(document.documentElement.lang || 'pt').slice(0,2).toLowerCase()] || CK.pt;

  var el = document.createElement('div');
  el.className = 'ond-ck'; el.setAttribute('role','dialog'); el.setAttribute('aria-label', ck.a);
  el.innerHTML = ''
    + '<div class="ond-ck-txt">' + ck.t + '</div>'
    + '<div class="ond-ck-btns">'
    + '<button class="ond-ck-btn ond-ck-no" type="button">' + ck.n + '</button>'
    + '<button class="ond-ck-btn ond-ck-yes" type="button">' + ck.y + '</button>'
    + '</div>';
  document.body.appendChild(el);
  setTimeout(function(){ el.classList.add('on'); }, 40);

  function close(){ el.classList.remove('on'); setTimeout(function(){ el.remove(); }, 400); }
  el.querySelector('.ond-ck-yes').addEventListener('click', function(){ grant(); save('granted'); close(); });
  el.querySelector('.ond-ck-no').addEventListener('click', function(){ save('denied'); close(); });
})();
