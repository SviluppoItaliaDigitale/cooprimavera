/* Effetti «premium» attivabili su richiesta, pagina per pagina.
   Si accendono con il front matter `effetti = [...]` (o `params.effetti_sito` per tutto il sito):
   3d, loader, parallasse, suoni, transizioni, particelle, mouse, scia, schede (oppure "tutti"). Guida: docs/effetti.md.
   JavaScript puro, nessuna libreria. Con «riduci movimento» restano solo i contenuti, fermi. */
(function () {
  "use strict";
  var html = document.documentElement;
  var attivi = (html.getAttribute("data-effetti") || "").split(/\s+/);
  function on(nome) { return attivi.indexOf(nome) !== -1; }
  var fermo = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var mouseVero = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var dpr = Math.min(window.devicePixelRatio || 1, 2);

  /* Posizione del puntatore condivisa da 3D, luce e scia */
  var puntatore = { x: innerWidth / 2, y: innerHeight / 2, nx: 0, ny: 0, dentro: false };
  window.addEventListener("pointermove", function (e) {
    puntatore.x = e.clientX; puntatore.y = e.clientY; puntatore.dentro = true;
    puntatore.nx = (e.clientX / innerWidth) * 2 - 1;
    puntatore.ny = (e.clientY / innerHeight) * 2 - 1;
  }, { passive: true });

  function memoria(chiave, valore) {
    try {
      if (valore === undefined) return localStorage.getItem(chiave);
      localStorage.setItem(chiave, valore);
    } catch (e) { return null; }
  }

  /* ================= 2. LOADER ================= */
  function avviaLoader() {
    var box = document.getElementById("ef-loader");
    if (!box) return;
    if (!html.classList.contains("ef-loader-on")) { box.remove(); return; }
    var num = box.querySelector(".ef-loader-perc span");
    var inizio = performance.now(), durata = 1400, chiuso = false;
    function chiudi() {
      if (chiuso) return; chiuso = true;
      if (num) num.textContent = "100";
      box.classList.add("ef-loader-via");
      html.classList.remove("ef-loader-on");
      suono("apri");
      setTimeout(function () { box.remove(); }, 700);
    }
    (function passo(t) {
      if (chiuso) return;
      var p = Math.min(1, (t - inizio) / durata);
      var v = Math.round((1 - Math.pow(1 - p, 3)) * 100);
      if (num) num.textContent = v;
      if (p < 1) requestAnimationFrame(passo); else chiudi();
    })(inizio);
    box.addEventListener("click", chiudi);
    document.addEventListener("keydown", chiudi, { once: true });
    setTimeout(chiudi, 2500); /* rete di sicurezza: mai bloccati */
  }

  /* ================= 3. PARALLASSE ================= */
  function avviaParallasse() {
    var el = Array.prototype.slice.call(document.querySelectorAll("[data-ef-parallasse]"));
    if (!el.length) return;
    var attesa = false;
    function aggiorna() {
      attesa = false;
      var h = innerHeight;
      el.forEach(function (n) {
        var f = parseFloat(n.getAttribute("data-ef-parallasse")) || 0.15;
        var r = (n.parentElement || n).getBoundingClientRect();
        if (r.bottom < -200 || r.top > h + 200) return;
        var centro = r.top + r.height / 2 - h / 2;
        n.style.transform = "translate3d(0," + (-centro * f).toFixed(1) + "px,0)";
      });
    }
    window.addEventListener("scroll", function () { if (!attesa) { attesa = true; requestAnimationFrame(aggiorna); } }, { passive: true });
    window.addEventListener("resize", aggiorna);
    aggiorna();
  }

  /* ================= 4. SUONI (sintetizzati, niente file) ================= */
  var audio = null, suoniAccesi = false;
  function contesto() {
    if (!audio) {
      var C = window.AudioContext || window.webkitAudioContext;
      if (!C) return null;
      audio = new C();
    }
    if (audio.state === "suspended") audio.resume();
    return audio;
  }
  function suono(tipo) {
    if (!suoniAccesi) return;
    var a = contesto(); if (!a) return;
    var t = a.currentTime, g = a.createGain();
    g.connect(a.destination);
    if (tipo === "tocco") { /* passaggio sopra un pulsante: tic leggerissimo */
      var o = a.createOscillator(); o.type = "sine"; o.frequency.setValueAtTime(1700, t);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.025, t + 0.005);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.05);
      o.connect(g); o.start(t); o.stop(t + 0.06);
    } else if (tipo === "clic") { /* clic: «pop» di una bolla di sapone */
      var b = a.createOscillator(); b.type = "sine";
      b.frequency.setValueAtTime(380, t); b.frequency.exponentialRampToValueAtTime(980, t + 0.09);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.09, t + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.14);
      b.connect(g); b.start(t); b.stop(t + 0.15);
    } else { /* "soffio" (cambio di sezione o di pagina) e "apri" (fine del loader): aria filtrata */
      var lung = tipo === "apri" ? 0.9 : 0.45;
      var buf = a.createBuffer(1, Math.floor(a.sampleRate * lung), a.sampleRate), d = buf.getChannelData(0);
      for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      var s = a.createBufferSource(); s.buffer = buf;
      var f = a.createBiquadFilter(); f.type = "bandpass"; f.Q.value = 0.9;
      f.frequency.setValueAtTime(tipo === "apri" ? 300 : 700, t);
      f.frequency.exponentialRampToValueAtTime(tipo === "apri" ? 2400 : 1800, t + lung);
      var picco = tipo === "apri" ? 0.07 : 0.035;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(picco, t + lung * 0.35);
      g.gain.exponentialRampToValueAtTime(0.0001, t + lung);
      s.connect(f); f.connect(g); s.start(t); s.stop(t + lung);
    }
  }
  function avviaSuoni() {
    if (!mouseVero) return; /* su telefono e tablet il pulsante coprirebbe i contenuti */
    suoniAccesi = memoria("ef-suoni") === "si";
    var b = document.createElement("button");
    b.type = "button"; b.className = "ef-suoni";
    var icona = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M4 9v6h4l5 4V5L8 9H4z"/>' +
      '<path class="ef-onde" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M16 9.5a3.5 3.5 0 0 1 0 5M18.5 7a7 7 0 0 1 0 10"/>' +
      '<path class="ef-muto" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M16 9l5 6M21 9l-5 6"/></svg>';
    function stato() {
      b.setAttribute("aria-pressed", suoniAccesi ? "true" : "false");
      b.setAttribute("aria-label", suoniAccesi ? "Disattiva i suoni del sito" : "Attiva i suoni del sito");
      b.title = suoniAccesi ? "Suoni attivi" : "Suoni spenti";
      b.innerHTML = icona + '<span class="ef-suoni-testo">' + (suoniAccesi ? "Suoni sì" : "Suoni no") + "</span>";
    }
    stato();
    b.addEventListener("click", function () {
      suoniAccesi = !suoniAccesi; memoria("ef-suoni", suoniAccesi ? "si" : "no"); stato();
      if (suoniAccesi) suono("clic");
    });
    document.body.appendChild(b);

    var ultimo = 0;
    document.addEventListener("pointerover", function (e) {
      var n = e.target.closest && e.target.closest("a, button, [data-tilt]");
      if (!n || n === b || (e.relatedTarget && n.contains(e.relatedTarget))) return;
      var ora = performance.now(); if (ora - ultimo < 60) return; ultimo = ora;
      suono("tocco");
    });
    document.addEventListener("click", function (e) {
      if (e.target.closest && e.target.closest("a, button") && !e.target.closest(".ef-suoni")) suono("clic");
    });
    if ("IntersectionObserver" in window) {
      var visti = new WeakSet();
      var io = new IntersectionObserver(function (voci) {
        voci.forEach(function (v) {
          if (v.isIntersecting && !visti.has(v.target)) { visti.add(v.target); if (scrollY > 50) suono("soffio"); }
        });
      }, { threshold: 0.35 });
      document.querySelectorAll("main > section").forEach(function (s) { io.observe(s); });
    }
  }

  /* ================= 4b. TRANSIZIONI fra pagine =================
     Il grosso lo fa il CSS (@view-transition, solo browser che la supportano);
     qui il soffio al cambio di pagina, se i suoni sono accesi. */
  function avviaTransizioni() {
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a || a.target || e.metaKey || e.ctrlKey) return;
      if (a.origin === location.origin && a.pathname !== location.pathname) suono("soffio");
    });
  }

  /* ================= 1 + 6. LOGO 3D ================= */
  function avviaFiore3D() {
    /* Il logo originale in 3D: il fiore (immagine vera del logo) prende spessore con strati
       sovrapposti e ruota nello spazio seguendo il mouse; l'ape, ritagliata dallo stesso file,
       gli vola davanti, oscilla e con lo scroll se ne va. Nessuna libreria: trasformazioni CSS 3D. */
    var box = document.querySelector("[data-ef-3d]");
    if (!box) return;
    var piccolo = innerWidth < 760;
    var scena = document.createElement("div"); scena.className = "ef-logo3d";
    var fiore = document.createElement("div"); fiore.className = "ef-logo3d-fiore";
    var ape = document.createElement("div"); ape.className = "ef-logo3d-ape";
    var ombra = document.createElement("div"); ombra.className = "ef-logo3d-ombra";
    var strati = piccolo ? 10 : 18, passo = piccolo ? 1.6 : 1.4;
    for (var i = strati - 1; i >= 0; i--) { /* dal fondo al davanti: i bordi più scuri danno lo spessore */
      var im = document.createElement("img");
      im.src = box.getAttribute("data-fiore"); im.alt = ""; im.decoding = "async";
      im.style.transform = "translateZ(" + (-i * passo).toFixed(1) + "px)";
      if (i > 0) im.style.filter = "brightness(" + (0.55 + 0.25 * (1 - i / strati)).toFixed(2) + ")";
      fiore.appendChild(im);
    }
    for (var j = 5; j >= 0; j--) {
      var ia = document.createElement("img");
      ia.src = box.getAttribute("data-ape"); ia.alt = ""; ia.decoding = "async";
      ia.style.transform = "translateZ(" + (-j * 1.2).toFixed(1) + "px)";
      ape.appendChild(ia);
    }
    scena.appendChild(fiore); scena.appendChild(ape);
    box.appendChild(ombra); box.appendChild(scena);
    var segue = on("mouse"), visibile = true, rx = 0, ry = 0, apertura = 0;
    box.closest("section").addEventListener("touchmove", function (e) {
      var t0 = e.touches[0]; puntatore.nx = t0.clientX / innerWidth * 2 - 1; puntatore.ny = t0.clientY / innerHeight * 2 - 1;
    }, { passive: true });
    var richiesta = 0;
    function pianifica() { if (!richiesta) richiesta = requestAnimationFrame(disegna); }
    if ("IntersectionObserver" in window) new IntersectionObserver(function (v) { visibile = v[0].isIntersecting; if (visibile) pianifica(); }).observe(box);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) pianifica(); });
    function disegna(ora) {
      richiesta = 0;
      if (!visibile || document.hidden) return;
      ora = ora || 0;
      var bb = box.getBoundingClientRect();
      var p = Math.min(1, Math.max(0, -bb.top / Math.max(1, bb.height * 0.8)));
      apertura += (p - apertura) * 0.08;
      /* rotazione: oscillazione lenta + mouse (o dito); con lo scroll il fiore gira e si allontana */
      var ty = Math.sin(ora * 0.0006) * 22 + (segue ? puntatore.nx * 30 : 0) + apertura * 200;
      var tx = Math.sin(ora * 0.0009) * 8 - (segue ? puntatore.ny * 20 : 0) + apertura * 25;
      ry += (ty - ry) * 0.07; rx += (tx - rx) * 0.07;
      var sc = 1 - apertura * 0.35;
      fiore.style.transform = "rotateX(" + rx.toFixed(2) + "deg) rotateY(" + ry.toFixed(2) + "deg) scale(" + sc.toFixed(3) + ")";
      /* l'ape vola sul posto davanti al fiore, ondeggia, e con lo scroll vola via in alto a destra */
      var volo = apertura * apertura;
      var bx = Math.sin(ora * 0.0021) * 10 + volo * bb.width * 0.9;
      var by = Math.sin(ora * 0.0033) * 8 - volo * bb.height * 0.8;
      var rz = Math.sin(ora * 0.0027) * 6 - volo * 20;
      ape.style.transform = "translate3d(" + bx.toFixed(1) + "px," + by.toFixed(1) + "px,46px) rotateX(" + (rx * 0.6).toFixed(2) + "deg) rotateY(" + (ry * 0.35).toFixed(2) + "deg) rotateZ(" + rz.toFixed(2) + "deg)";
      scena.style.opacity = (1 - apertura * 0.85).toFixed(3);
      ombra.style.transform = "translateX(-50%) scale(" + (sc * (1 + Math.sin(ora * 0.0033) * 0.04)).toFixed(3) + ", 1)";
      ombra.style.opacity = (0.55 * (1 - apertura)).toFixed(3);
      pianifica();
    }
    pianifica();
  }

  /* ================= 6b. LUCE che segue il mouse nell'eroe ================= */
  function avviaLuce() {
    var eroe = document.querySelector("[data-ef-luce]");
    if (!eroe || !mouseVero) return;
    eroe.classList.add("ef-luce-on");
    eroe.addEventListener("pointermove", function (e) {
      var r = eroe.getBoundingClientRect();
      eroe.style.setProperty("--ef-mx", (e.clientX - r.left) + "px");
      eroe.style.setProperty("--ef-my", (e.clientY - r.top) + "px");
    }, { passive: true });
  }

  /* ================= 7. SCIA di vapore dietro il cursore ================= */
  function avviaScia() {
    var cv = document.createElement("canvas"), cx = cv.getContext("2d");
    cv.className = "ef-scia"; cv.setAttribute("aria-hidden", "true");
    document.body.appendChild(cv);
    function misura() { cv.width = innerWidth * dpr; cv.height = innerHeight * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); }
    misura(); window.addEventListener("resize", misura);
    var sbuffi = [], vivo = false, ux = -1, uy = -1;
    function sbuffa(x, y) {
      var d = ux < 0 ? 99 : Math.hypot(x - ux, y - uy);
      if (d < 5) return;
      ux = x; uy = y;
      var quanti = Math.min(4, 1 + Math.floor(d / 22));
      for (var i = 0; i < quanti; i++) sbuffi.push({ x: x + (Math.random() - 0.5) * 10, y: y + (Math.random() - 0.5) * 10,
        r: 9 + Math.random() * 8, cresce: 0.5 + Math.random() * 0.5, vx: (Math.random() - 0.5) * 0.6, vy: -0.35 - Math.random() * 0.6, vita: 1 });
      if (sbuffi.length > 180) sbuffi.splice(0, sbuffi.length - 180);
      if (!vivo) { vivo = true; requestAnimationFrame(passo); }
    }
    /* mouse sul computer, dito sul telefono */
    window.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") sbuffa(e.clientX, e.clientY); }, { passive: true });
    window.addEventListener("touchmove", function (e) { var t = e.touches[0]; if (t) sbuffa(t.clientX, t.clientY); }, { passive: true });
    window.addEventListener("touchend", function () { ux = -1; }, { passive: true });
    function passo() {
      cx.clearRect(0, 0, innerWidth, innerHeight);
      for (var i = sbuffi.length - 1; i >= 0; i--) {
        var s = sbuffi[i];
        s.vita -= 0.016; s.r += s.cresce; s.x += s.vx; s.y += s.vy; s.vx *= 0.99;
        if (s.vita <= 0) { sbuffi.splice(i, 1); continue; }
        var g = cx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r);
        g.addColorStop(0, "rgba(255,255,255," + (0.5 * s.vita).toFixed(3) + ")");
        g.addColorStop(0.4, "rgba(216,236,156," + (0.38 * s.vita).toFixed(3) + ")");
        g.addColorStop(1, "rgba(159,198,61,0)");
        cx.fillStyle = g; cx.beginPath(); cx.arc(s.x, s.y, s.r, 0, Math.PI * 2); cx.fill();
      }
      if (sbuffi.length) requestAnimationFrame(passo); else vivo = false;
    }
  }

  /* ================= 9. SCHEDE ANIMATE =================
     Schede dei servizi, valori, notizie e foto: lampo di luce quando entrano nello schermo,
     riflesso che segue il mouse e foto che scorrono con lo scroll dentro la cornice;
     pulsanti e voci degli elenchi attirati dal mouse. Usa la proprietà CSS «translate»,
     che si somma alle animazioni già presenti senza toglierle. */
  function avviaSchede() {
    var schede = Array.prototype.slice.call(document.querySelectorAll("main [data-tilt], main .notizia-riga a, main .banda-immagine"));
    if (!schede.length) return;
    document.documentElement.classList.add("ef-schede-on");
    schede.forEach(function (c) {
      var r = document.createElement("span"); r.className = "ef-riflesso"; r.setAttribute("aria-hidden", "true");
      c.appendChild(r);
      if (mouseVero) c.addEventListener("pointermove", function (e) {
        var b = c.getBoundingClientRect();
        c.style.setProperty("--ef-gx", ((e.clientX - b.left) / b.width * 100).toFixed(1) + "%");
        c.style.setProperty("--ef-gy", ((e.clientY - b.top) / b.height * 100).toFixed(1) + "%");
      }, { passive: true });
    });
    if ("IntersectionObserver" in window) { /* lampo all'ingresso, una volta per scheda, in fila */
      var io = new IntersectionObserver(function (voci) {
        var n = 0;
        voci.forEach(function (v) {
          if (!v.isIntersecting) return;
          var c = v.target; io.unobserve(c);
          setTimeout(function () { c.classList.add("ef-lucida"); }, 120 * n++);
        });
      }, { threshold: 0.45 });
      schede.forEach(function (c) { io.observe(c); });
    }
    /* foto che scorrono, legate alla posizione nello schermo */
    var foto = schede.map(function (c) { return c.querySelector("img"); });
    var attesa = false;
    function aggiorna() {
      attesa = false;
      var h = innerHeight;
      for (var i = 0; i < schede.length; i++) {
        var c = schede[i], b = c.getBoundingClientRect();
        if (b.bottom < -50 || b.top > h + 50) continue;
        var p = Math.max(-1, Math.min(1, (b.top + b.height / 2 - h / 2) / (h / 2)));
        /* niente rotazione delle schede con lo scroll: la prospettiva della griglia le deformava
           e sul telefono una scheda arrivava a toccare l'altra; si muove solo la foto, dentro la cornice */
        if (foto[i]) foto[i].style.translate = "0 " + (p * -14).toFixed(1) + "px";
      }
    }
    window.addEventListener("scroll", function () { if (!attesa) { attesa = true; requestAnimationFrame(aggiorna); } }, { passive: true });
    window.addEventListener("resize", aggiorna);
    aggiorna();
    /* pulsanti e voci degli elenchi attirati dal mouse */
    if (mouseVero) document.querySelectorAll("main .bottone, main .settori li").forEach(function (el) {
      el.addEventListener("pointermove", function (e) {
        var b = el.getBoundingClientRect();
        var dx = (e.clientX - b.left - b.width / 2) / b.width, dy = (e.clientY - b.top - b.height / 2) / b.height;
        var forza = el.tagName === "LI" ? 4 : 8; /* le voci degli elenchi sono vicine: si muovono meno */
        el.style.translate = (dx * forza).toFixed(1) + "px " + (dy * forza * 0.7).toFixed(1) + "px";
      }, { passive: true });
      el.addEventListener("pointerleave", function () { el.style.translate = ""; });
    });
  }

  function avvia() {
    if (on("loader")) avviaLoader();
    if (on("suoni")) avviaSuoni();
    if (on("transizioni")) avviaTransizioni();
    if (fermo) return; /* riduci movimento: niente effetti in movimento */
    if (on("parallasse")) avviaParallasse();
    if (on("3d")) avviaFiore3D();
    if (on("mouse")) avviaLuce();
    if (on("scia")) avviaScia();
    if (on("schede")) avviaSchede();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", avvia); else avvia();
})();
