/* Minx – Sound-Effekte und Minecraft-Musik.
   Die Klick-, Hover- und Zähl-Geräusche stammen aus "Interface Sounds" von
   Kenney (CC0, siehe KENNEY-LICENSE.txt). Die Musik läuft als eingebetteter
   Player der offiziellen C418-Uploads auf YouTube – sie wird nicht
   mitgeliefert, sondern dort abgespielt. Browser starten Ton erst nach einem
   Klick, deshalb alles erst nach der ersten Interaktion. */
(() => {
  'use strict';

  /* ---------- Effekte (WebAudio) ---------- */
  const DATEIEN = {
    hover: '/audio/hover.mp3', klick: '/audio/klick.mp3', tick: '/audio/tick.mp3',
    ding: '/audio/ding.mp3', wisch: '/audio/wisch.mp3'
  };
  const SFX = window.SFX = { bereit: false };
  let ac = null, master = null, bus = null, puffer = {};
  const LAUT = { hover: .11, klick: .3, tick: .16, ding: .22, wisch: .2 };

  async function init() {
    if (ac) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ac = new AC();
    master = ac.createGain(); master.gain.value = 1; master.connect(ac.destination);
    bus = ac.createGain(); bus.gain.value = .8; bus.connect(master);
    await Promise.all(Object.entries(DATEIEN).map(async ([k, url]) => {
      try { const r = await fetch(url); if (r.ok) puffer[k] = await ac.decodeAudioData(await r.arrayBuffer()); }
      catch (e) { /* fehlt: einfach stumm */ }
    }));
    SFX.bereit = true;
  }
  function spiel(name, laut, tempo) {
    if (!ac || !puffer[name]) return;
    const q = ac.createBufferSource(); q.buffer = puffer[name];
    q.playbackRate.value = tempo || 1;
    const g = ac.createGain(); g.gain.value = laut !== undefined ? laut : LAUT[name];
    q.connect(g); g.connect(bus); q.start();
  }
  SFX.klick = () => spiel('klick');
  SFX.wisch = (laut, tempo) => spiel('wisch', laut || LAUT.wisch, tempo || .85);
  SFX.ding = () => spiel('ding');
  SFX.ton = () => spiel('klick', .12, 1.5);

  let letzteHover = 0;
  SFX.hover = () => {
    const t = performance.now();
    if (t - letzteHover < 140) return; letzteHover = t;
    spiel('hover', LAUT.hover, 1 + Math.random() * .1);
  };

  /* Zähl-Geräusch: dicht am Anfang, ausklingend am Ende, mit steigender
     Tonhöhe – zuletzt ein kurzer "Ding". */
  SFX.zahl = (dauerMs) => {
    if (!ac) return;
    const n = Math.min(40, Math.round(dauerMs / 55));
    for (let i = 0; i < n; i++) {
      const p = i / n, t = p * p * (3 - 2 * p);       // vorn dicht, hinten dünn
      const wann = ac.currentTime + t * (dauerMs / 1000);
      const q = ac.createBufferSource(); q.buffer = puffer.tick;
      q.playbackRate.value = 1.3 + p * 1.2 + Math.random() * .1;
      const g = ac.createGain(); g.gain.value = LAUT.tick * (1 - p * .6);
      q.connect(g); g.connect(bus); q.start(wann);
    }
    if (puffer.ding) {
      const q = ac.createBufferSource(); q.buffer = puffer.ding; q.playbackRate.value = 1.35;
      const g = ac.createGain(); g.gain.value = LAUT.ding * .8;
      q.connect(g); g.connect(bus); q.start(ac.currentTime + dauerMs / 1000);
    }
  };

  const erste = () => { init(); window.removeEventListener('pointerdown', erste); window.removeEventListener('keydown', erste); };
  window.addEventListener('pointerdown', erste);
  window.addEventListener('keydown', erste);

  /* Delegierte Auslöser: Hover auf Links/Knöpfen, Klick auf dieselben. */
  document.addEventListener('pointerover', e => {
    const el = e.target.closest && e.target.closest('a, button, [data-ton]');
    if (!el || e.relatedTarget && el.contains(e.relatedTarget)) return;
    if (el.dataset.keinton !== undefined) return;
    SFX.hover();
  });
  document.addEventListener('pointerdown', e => {
    const el = e.target.closest && e.target.closest('a, button, [data-ton]');
    if (!el || el.dataset.keinton !== undefined) return;
    init().then(SFX.klick);
  });
  document.addEventListener('DOMContentLoaded', () => init());

  /* ---------- Musik: offizielle C418-Uploads auf YouTube ---------- */
  const STUECKE = [
    ['o3_InDEtpLA', 'Subwoofer Lullaby'],
    ['KdOD0fZs_XU', 'Mice on Venus'],
    ['LRQuwCBIoCs', 'Equinoxe'],
    ['D09Okc11afI', 'Haggstrom'],
    ['6wv84OUmnwg', 'Key']
  ];
  const Musik = window.Musik = { an: false, titel: '', index: 0 };
  let spieler = null, fertig = false, will = false, verzoegert = null;

  function meldung() {
    document.querySelectorAll('[data-musik]').forEach(el => {
      el.setAttribute('aria-pressed', Musik.an ? 'true' : 'false');
      el.classList.toggle('an', Musik.an);
      const t = el.querySelector('.musik-titel');
      if (t) t.textContent = Musik.an ? (Musik.titel || 'Musik') : 'Musik';
    });
    window.dispatchEvent(new CustomEvent('musik', { detail: { an: Musik.an, titel: Musik.titel } }));
  }
  function naechster(i) {
    Musik.index = ((i % STUECKE.length) + STUECKE.length) % STUECKE.length;
    Musik.titel = STUECKE[Musik.index][1];
    if (spieler && Musik.an) {
      const id = STUECKE[Musik.index][0];
      try { spieler.loadVideoById(id); } catch (e) { spieler.cueVideoById(id); spieler.playVideo(); }
    }
    meldung();
  }
  function apiLaden() {
    if (window.YT && window.YT.Player) return Promise.resolve();
    if (!verzoegert) {
      verzoegert = new Promise(res => { window.onYouTubeIframeAPIReady = res; });
      const s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; document.head.appendChild(s);
    }
    return verzoegert;
  }
  Musik.toggle = async () => {
    if (!Musik.an) {
      will = true;
      if (!spieler) {
        const box = document.createElement('div'); box.id = 'yt-musik';
        box.style.cssText = 'position:fixed;right:10px;bottom:88px;width:160px;height:90px;opacity:.4;z-index:3';
        if (matchMedia('(max-width:640px)').matches) box.style.cssText = 'position:fixed;right:6px;bottom:88px;width:112px;height:63px;opacity:.25;z-index:3';
        document.body.appendChild(box);
        await apiLaden();
        spieler = new window.YT.Player('yt-musik', {
          videoId: STUECKE[0][0],
          playerVars: { autoplay: 0, controls: 1, rel: 0, playsinline: 1, origin: location.origin },
          events: {
            onReady: () => { fertig = true; if (will) anfangen(); },
            onStateChange: e => {
              if (e.data === 0) naechster(Musik.index + 1);           // zu Ende → nächstes Stück
              if (e.data === 2 && Musik.an) Musik.an = false, meldung(); // pausiert (im Widget) → aus
              if (e.data === 1) Musik.titel = STUECKE[Musik.index][1], meldung();
            },
            onError: () => naechster(Musik.index + 1)                  // nicht abspielbar → weiter
          }
        });
        Musik.titel = STUECKE[0][1];
      } else if (fertig) anfangen();
      meldung();
    } else {
      will = false; Musik.an = false;
      if (spieler) { try { spieler.pauseVideo(); } catch (e) {} }
      meldung();
    }
  };
  function anfangen() {
    if (!will || !spieler) return;
    spieler.setVolume(50);
    spieler.seekTo(0);
    spieler.playVideo();
    Musik.an = true; Musik.titel = STUECKE[Musik.index][1];
    meldung();
  }
  document.addEventListener('click', e => {
    const el = e.target.closest && e.target.closest('[data-musik]');
    if (el) Musik.toggle();
  });
})();
