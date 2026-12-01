/* Effetti «premium» attivabili su richiesta, pagina per pagina.
   Si accendono con il front matter `effetti = [...]` (o `params.effetti_sito` per tutto il sito):
   3d, loader, parallasse, suoni, transizioni, particelle, mouse, scia (oppure "tutti"). Guida: docs/effetti.md.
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

  /* ================= 1 + 5 + 6. FIORE 3D a punti =================
     Cinque petali a goccia come nel fiore del logo. Segue il mouse (mouse tracking),
     si apre in mille punti con lo scroll e scansa il cursore (particelle interattive). */
  function avviaFiore3D() {
    var box = document.querySelector("[data-ef-3d]");
    if (!box) return;
    var cv = document.createElement("canvas"), cx = cv.getContext("2d");
    box.appendChild(cv);
    var piccolo = innerWidth < 760;
    var N = piccolo ? 1500 : 3200, punti = [];
    var verdi = ["#9fc63d", "#b7d665", "#d8ec9c"], scuro = ["#627c26", "#7d9a35"];
    var tanA = 0.32 / Math.sqrt(0.68 * 0.68 - 0.32 * 0.32), xTang = (0.68 * 0.68 - 0.32 * 0.32) / 0.68;
    function dentroPetalo(x, y) {
      if (Math.hypot(x - 0.68, y) <= 0.32) return true;
      return x >= 0 && x <= xTang && Math.abs(y) <= x * tanA;
    }
    /* petali disposti come nel logo (y verso il basso): in alto, in alto a sinistra (scuro),
       in basso a sinistra, in basso, in basso a destra; in alto a destra resta il posto dell'ape */
    var angoli = [-90, -155, 155, 100, 35];
    var perPetalo = Math.floor(N * 0.19);
    for (var k = 0; k < 5; k++) {
      var ang = angoli[k] * Math.PI / 180, ca = Math.cos(ang), sa = Math.sin(ang);
      for (var n = 0; n < perPetalo; n++) {
        var x, y, bordo = n < perPetalo * 0.35;
        if (bordo) { /* contorno: più punti sul bordo, il disegno si legge meglio */
          var t = Math.random();
          if (t < 0.62) { var th = (Math.random() * 1.62 - 0.81) * Math.PI; x = 0.68 + 0.32 * Math.cos(th); y = 0.32 * Math.sin(th); }
          else { x = Math.random() * xTang; y = (Math.random() < 0.5 ? -1 : 1) * x * tanA; }
        } else {
          do { x = Math.random(); y = Math.random() * 0.64 - 0.32; } while (!dentroPetalo(x, y));
        }
        var z = 0.34 * x * x + (Math.random() - 0.5) * 0.02; /* petalo a coppa */
        punti.push(nuovoPunto(x * ca - y * sa, x * sa + y * ca, z, k === 1 ? scuro : verdi, bordo));
      }
    }
    while (punti.length < N) { /* cuore del fiore */
      var u = Math.random() * 2 * Math.PI, r = Math.sqrt(Math.random()) * 0.09;
      punti.push(nuovoPunto(Math.cos(u) * r, Math.sin(u) * r, 0.03 + Math.random() * 0.04, ["#ffffff", "#f4f8e8"], true));
    }
    function nuovoPunto(x, y, z, tav, bordo) {
      var dx = Math.random() - 0.5, dy = Math.random() - 0.5, dz = Math.random() - 0.5, l = Math.hypot(dx, dy, dz) || 1;
      return { x: x, y: y, z: z, dx: dx / l, dy: dy / l, dz: dz / l, v: 0.6 + Math.random() * 1.4,
        c: tav[Math.floor(Math.random() * tav.length)], s: bordo ? 1.25 : 0.95, ox: 0, oy: 0 };
    }

    /* ---- L'ape del logo, fatta di punti scuri come nel disegno originale: testa con antenne
       in alto, addome a strisce verso il basso a destra, ali grandi verso l'alto a destra.
       Misure ricavate dal logo (petalo = 1). Vola sul posto, batte le ali e con lo scroll se ne va ---- */
    var ape = [], ali = [];
    var nero = "#11160b";
    function puntoApe(x, y, z, s) { ape.push({ x: x, y: y, z: z, s: s, ox: 0, oy: 0 }); }
    var ax0 = 0.84, ay0 = 0.52, al0 = Math.hypot(ax0, ay0); ax0 /= al0; ay0 /= al0; /* asse del corpo */
    var px0 = ay0, py0 = -ax0;                                                     /* perpendicolare */
    var testa = [0.28, -0.36], torace = [0.45, -0.25], addome0 = [0.55, -0.19], lungAddome = 0.67;
    var nApe = piccolo ? 520 : 1000;
    while (ape.length < nApe) {
      var parte = Math.random(), v;
      if (parte < 0.6) { /* addome: si allarga e poi finisce a punta; tre strisce vuote come nel logo */
        var t = Math.random();
        if ((t > 0.3 && t < 0.36) || (t > 0.52 && t < 0.58) || (t > 0.72 && t < 0.77)) continue;
        var rag = 0.17 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.08 + t * 0.95)), 0.8);
        var an = Math.random() * 2 * Math.PI, rr2 = rag * (Math.random() < 0.6 ? 1 : Math.sqrt(Math.random()));
        puntoApe(addome0[0] + ax0 * t * lungAddome + px0 * Math.cos(an) * rr2,
                 addome0[1] + ay0 * t * lungAddome + py0 * Math.cos(an) * rr2, 0.14 + Math.sin(an) * rr2 * 0.6, 1.25);
      } else if (parte < 0.8) {
        v = sfera(0.12); puntoApe(torace[0] + v[0], torace[1] + v[1], 0.14 + v[2] * 0.6, 1.25);
      } else if (parte < 0.92) {
        v = sfera(0.095); puntoApe(testa[0] + v[0], testa[1] + v[1], 0.14 + v[2] * 0.6, 1.25);
      } else { /* due antenne che salgono e si piegano in avanti */
        var lato = Math.random() < 0.5 ? 0 : 0.07, s2 = Math.random();
        puntoApe(testa[0] - 0.02 + lato + s2 * 0.06 + s2 * s2 * 0.08, testa[1] - 0.06 - s2 * 0.46, 0.14, 1.1);
      }
    }
    var dirAla = [[0.84, -0.54], [0.55, -0.83]];   /* ala davanti e ala dietro */
    var nAli = piccolo ? 340 : 700;
    for (var j = 0; j < nAli; j++) {
      var dietro = j % 2, uu, vv;
      if (Math.random() < 0.4) { var t3 = Math.random() * 2 * Math.PI; uu = Math.cos(t3); vv = Math.sin(t3); }
      else { do { uu = Math.random() * 2 - 1; vv = Math.random() * 2 - 1; } while (uu * uu + vv * vv > 1); }
      ali.push({ u: (uu + 1) * (dietro ? 0.32 : 0.38), v: vv * (dietro ? 0.16 : 0.2), dietro: dietro, ox: 0, oy: 0 });
    }
    function sfera(rr) {
      var a1 = Math.random() * 2 * Math.PI, b1 = Math.acos(2 * Math.random() - 1), r1 = rr * Math.cbrt(Math.random());
      return [r1 * Math.sin(b1) * Math.cos(a1), r1 * Math.sin(b1) * Math.sin(a1), r1 * Math.cos(b1)];
    }

    var L = 0, A = 0, rotX = -0.3, rotY = 0, girata = 0, apertura = 0, visibile = true;
    function misura() {
      var r = box.getBoundingClientRect();
      L = r.width; A = r.height;
      cv.width = L * dpr; cv.height = A * dpr; cv.style.width = L + "px"; cv.style.height = A + "px";
      cx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    misura(); window.addEventListener("resize", misura);
    /* un solo ciclo di disegno alla volta, anche quando osservatore e visibilità lo richiamano */
    var richiesta = 0;
    function pianifica() { if (!richiesta) richiesta = requestAnimationFrame(disegna); }
    if ("IntersectionObserver" in window) new IntersectionObserver(function (v) { visibile = v[0].isIntersecting; if (visibile) pianifica(); }).observe(box);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) pianifica(); });
    var interattivo = on("particelle"), segue = on("mouse");
    /* sul telefono il dito fa da cursore: i punti scansano il tocco */
    box.closest("section").addEventListener("touchmove", function (e) {
      var t0 = e.touches[0]; puntatore.x = t0.clientX; puntatore.y = t0.clientY; puntatore.dentro = true;
    }, { passive: true });
    var cY, sY, cX, sX, scala, ox, oy, cam = 2.6, mx, my, raggioSpinta;
    function disegnaPunto(q, x, y, z, colore, dim0, alfa) {
      var x1 = x * cY + z * sY, z1 = -x * sY + z * cY;
      var y1 = y * cX - z1 * sX, z2 = y * sX + z1 * cX;
      var prosp = cam / (cam + z2);
      var sx = ox + x1 * scala * prosp, sy = oy + y1 * scala * prosp;
      if (interattivo && puntatore.dentro) { /* il cursore scansa i punti, che poi tornano */
        var ddx = sx + q.ox - mx, ddy = sy + q.oy - my, d2 = ddx * ddx + ddy * ddy;
        if (d2 < raggioSpinta * raggioSpinta) { var dd = Math.sqrt(d2) || 1, forza = (1 - dd / raggioSpinta) * 10; q.ox += ddx / dd * forza; q.oy += ddy / dd * forza; }
      }
      q.ox *= 0.9; q.oy *= 0.9;
      cx.globalAlpha = Math.max(0.3, Math.min(1, alfa * (0.8 + (1 - z2) * 0.25)));
      cx.fillStyle = colore;
      var dim = dim0 * prosp * (piccolo ? 1.5 : 2.2);
      cx.fillRect(sx + q.ox - dim / 2, sy + q.oy - dim / 2, dim, dim);
    }
    function disegna(ora) {
      richiesta = 0;
      if (!visibile || document.hidden) return;
      ora = ora || 0;
      /* si apre quando il fiore comincia a uscire dallo schermo in alto (anche sul telefono, dove sta più in basso) */
      var bb = box.getBoundingClientRect();
      var p = Math.min(1, Math.max(0, -bb.top / Math.max(1, bb.height * 0.75)));
      apertura += (p - apertura) * 0.08;
      girata = Math.sin(ora * 0.0004) * 0.45 + apertura * 2.6; /* oscilla, non si mette mai di taglio */
      var tx = -0.3 + (segue ? puntatore.ny * 0.4 : 0), ty = segue ? puntatore.nx * 0.6 : 0;
      rotX += (tx - rotX) * 0.06; rotY += (ty - rotY) * 0.06;
      cY = Math.cos(rotY + girata); sY = Math.sin(rotY + girata); cX = Math.cos(rotX); sX = Math.sin(rotX);
      scala = Math.min(L, A) * (L < 600 ? 0.4 : 0.34); ox = L * 0.42; oy = A * (L < 600 ? 0.6 : 0.56); /* il fiore a sinistra, l'ape a destra */
      var b = box.getBoundingClientRect(); mx = puntatore.x - b.left; my = puntatore.y - b.top;
      raggioSpinta = Math.min(L, A) * 0.18;
      var respiro = 1 + Math.sin(ora * 0.0012) * 0.02;
      cx.clearRect(0, 0, L, A);
      var svanisce = 1 - apertura * 0.75;
      for (var i = 0; i < punti.length; i++) {
        var q = punti[i], e = apertura * apertura * 1.8 * q.v;
        disegnaPunto(q, (q.x + q.dx * e) * respiro, (q.y + q.dy * e) * respiro, q.z + q.dz * e, q.c, q.s, svanisce);
      }
      /* ape: vola sul posto, poi con lo scroll se ne va verso l'alto a destra */
      var volo = apertura * apertura * 2.4;
      var bx = Math.sin(ora * 0.0021) * 0.035 + volo * 0.9;
      var by = Math.sin(ora * 0.0033) * 0.03 - volo * 0.7;
      var vistaApe = 1 - apertura * 0.6;
      for (var k2 = 0; k2 < ape.length; k2++) {
        var w = ape[k2];
        disegnaPunto(w, w.x + bx, w.y + by, w.z, nero, w.s, vistaApe);
      }
      var battito = Math.sin(ora * 0.045); /* circa sette battiti al secondo */
      for (var k3 = 0; k3 < ali.length; k3++) {
        var al = ali[k3], d = dirAla[al.dietro];
        var fl = battito * 0.85 + (al.dietro ? 0.3 : 0);
        var c1 = Math.cos(fl), s1 = Math.sin(fl);
        /* l'ala parte dal torace e ruota attorno all'attacco, verso chi guarda e indietro */
        var wx = torace[0] + bx + d[0] * al.u * c1 + (-d[1]) * al.v;
        var wy = torace[1] + by + d[1] * al.u * c1 + d[0] * al.v;
        disegnaPunto(al, wx, wy, 0.2 + al.u * s1, al.dietro ? "#2a331c" : nero, 1.1, 0.85 * vistaApe);
      }
      cx.globalAlpha = 1;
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

  function avvia() {
    if (on("loader")) avviaLoader();
    if (on("suoni")) avviaSuoni();
    if (on("transizioni")) avviaTransizioni();
    if (fermo) return; /* riduci movimento: niente effetti in movimento */
    if (on("parallasse")) avviaParallasse();
    if (on("3d")) avviaFiore3D();
    if (on("mouse")) avviaLuce();
    if (on("scia")) avviaScia();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", avvia); else avvia();
})();
