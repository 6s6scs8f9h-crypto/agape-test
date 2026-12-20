/* 3R Geoeconomic Architects, site behaviour (no dependencies) */
(function () {
  'use strict';
  var html = document.documentElement;
  html.classList.remove('no-js');

  /* ---------- Language ---------- */
  var KEY = '3r-lang';
  function pickLang() {
    var q = new URLSearchParams(location.search).get('lang');
    if (q === 'en' || q === 'fr') return q;
    try { var s = localStorage.getItem(KEY); if (s === 'en' || s === 'fr') return s; } catch (e) {}
    return (navigator.language || 'en').toLowerCase().indexOf('fr') === 0 ? 'fr' : 'en';
  }
  function setLang(l) {
    html.lang = l;
    try { localStorage.setItem(KEY, l); } catch (e) {}
    document.querySelectorAll('.lang button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.set === l)); });
    // translated attributes: data-en-title / data-fr-title, data-en-alt, data-en-aria-label ...
    document.querySelectorAll('[data-i18n-attr]').forEach(function (el) {
      el.dataset.i18nAttr.split(',').forEach(function (a) {
        var v = el.getAttribute('data-' + l + '-' + a); if (v != null) el.setAttribute(a, v);
      });
    });
    var t = document.querySelector('meta[name="title-' + l + '"]');
    if (t) document.title = t.content;
    var d = document.querySelector('meta[name="description"]'), dl = document.querySelector('meta[name="description-' + l + '"]');
    if (d && dl) d.content = dl.content;
    document.dispatchEvent(new CustomEvent('langchange', { detail: l }));
  }
  setLang(pickLang());
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.lang button'); if (b) setLang(b.dataset.set);
  });

  /* ---------- Header ---------- */
  var hdr = document.querySelector('.hdr');
  if (hdr && !hdr.classList.contains('hdr--page')) {
    var onScroll = function () { hdr.classList.toggle('is-solid', window.scrollY > window.innerHeight * 0.6); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  }
  var burger = document.querySelector('.burger');
  if (burger) {
    burger.addEventListener('click', function () {
      var open = hdr.classList.toggle('nav-open'); burger.setAttribute('aria-expanded', String(open));
    });
    document.querySelectorAll('.nav a').forEach(function (a) {
      a.addEventListener('click', function () { hdr.classList.remove('nav-open'); burger.setAttribute('aria-expanded', 'false'); });
    });
  }

  /* active section in nav */
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav a[href^="#"]'));
  if ('IntersectionObserver' in window && links.length) {
    var io = new IntersectionObserver(function (ents) {
      ents.forEach(function (en) {
        if (en.isIntersecting) links.forEach(function (a) { a.setAttribute('aria-current', String(a.getAttribute('href') === '#' + en.target.id)); });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    links.forEach(function (a) { var s = document.querySelector(a.getAttribute('href')); if (s) io.observe(s); });
  }

  /* ---------- Reveal on scroll ---------- */
  var rv = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    var ro = new IntersectionObserver(function (ents) {
      ents.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); ro.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (el) { ro.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* ---------- Welcome film ---------- */
  var hero = document.querySelector('.hero');
  var video = document.getElementById('welcome');
  if (hero && video) {
    var base = video.dataset.base; // e.g. assets/video/welcome
    var portrait = window.matchMedia('(max-aspect-ratio: 4/5)');
    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var btnPlay = document.getElementById('film-play'), btnReplay = document.getElementById('film-replay');
    var bar = hero.querySelector('.hero__progress');

    var ext = video.canPlayType('video/mp4; codecs="avc1.640028"') ? '.mp4' : '.webm';
    var current = video.dataset.current || '';   // already chosen by the inline script in index.html
    function load(autoplay) {
      var src = base + '-' + html.lang + (portrait.matches ? '-portrait' : '');
      if (src === current) return;
      current = src;
      video.poster = src + (reduced ? '-poster.jpg' : '-start.jpg');
      video.src = src + ext;
      hero.classList.remove('is-ended');
      if (autoplay && !reduced) { var p = video.play(); if (p && p.catch) p.catch(function () { setState(); }); }
      else hero.classList.add('is-ended');
      setState();
    }
    function setState() {
      var playing = !video.paused && !video.ended;
      html.classList.toggle('film-on', playing);
      btnPlay.querySelector('.i-pause').style.display = playing ? '' : 'none';
      btnPlay.querySelector('.i-play').style.display = playing ? 'none' : '';
      btnPlay.setAttribute('aria-label', btnPlay.getAttribute('data-' + html.lang + '-' + (playing ? 'pause' : 'play')));
    }
    video.addEventListener('play', setState);
    video.addEventListener('pause', setState);
    video.addEventListener('ended', function () { hero.classList.add('is-ended'); setState(); });
    video.addEventListener('timeupdate', function () { if (video.duration) bar.style.width = (video.currentTime / video.duration * 100) + '%'; });
    btnPlay.addEventListener('click', function () { if (video.paused || video.ended) video.play(); else video.pause(); });
    btnReplay.addEventListener('click', function () { video.currentTime = 0; hero.classList.remove('is-ended'); video.play(); });
    document.addEventListener('langchange', function () { load(true); });
    if (portrait.addEventListener) portrait.addEventListener('change', function () { load(!video.paused); });
    load(true);
    if (reduced) hero.classList.add('is-ended');
    setState();
    // pause when off screen to save battery
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) {
      if (!e[0].isIntersecting && !video.paused) video.pause();
    }, { threshold: 0.15 }).observe(hero);
  }

  /* ---------- Year ---------- */
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();

/* Videos: no context menu, one plays at a time */
document.querySelectorAll('.vid video').forEach(function(v,_,all){
  v.addEventListener('contextmenu',function(e){e.preventDefault();});
  v.addEventListener('play',function(){all.forEach(function(o){if(o!==v)o.pause();});});
});

/* Share buttons: native share sheet where available, otherwise copy the link */
document.querySelectorAll('[data-share]').forEach(function(b){
  b.addEventListener('click',function(){
    var l=document.documentElement.lang==='fr'?'fr':'en';
    var url=location.origin+location.pathname+(l==='fr'?'?lang=fr':'');
    var title=document.title;
    if(navigator.share){navigator.share({title:title,url:url}).catch(function(){});return;}
    var done=function(){var lab=b.querySelector('.share__label'),old=lab.innerHTML;lab.textContent=b.getAttribute('data-'+l+'-done');setTimeout(function(){lab.innerHTML=old;},2000);};
    if(navigator.clipboard){navigator.clipboard.writeText(url).then(done,function(){prompt('',url);});}else{prompt('',url);}
  });
});
document.querySelectorAll('.vpage video').forEach(function(v){v.addEventListener('contextmenu',function(e){e.preventDefault();});});
