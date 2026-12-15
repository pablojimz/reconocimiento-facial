/* Navegación, transiciones, notas y escenas de la presentación.
   Base: deck.js de la plantilla de presentaciones-animadas. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const stage = $('#stage'), slides = $$('.slide'), body = document.body;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Escenario fijo de 1600×900 escalado a la ventana */
  const fit = () => stage.style.setProperty('--k', Math.min(innerWidth / 1600, innerHeight / 900));
  addEventListener('resize', fit); fit();

  /* Temporizadores de escena: se cancelan al cambiar de diapositiva */
  let timers = [], cleanups = [];
  const later = (fn, ms) => { const id = setTimeout(fn, ms); timers.push(id); return id; };
  const every = (fn, ms) => { const id = setInterval(fn, ms); timers.push(id); return id; };
  const onLeave = (fn) => cleanups.push(fn);
  const clearScene = () => {
    timers.forEach((t) => { clearTimeout(t); clearInterval(t); }); timers = [];
    cleanups.forEach((f) => f()); cleanups = [];
  };
  const loop = (steps, period) => {
    const run = () => steps.forEach(([t, f]) => later(f, t));
    run(); if (period) every(run, period);
  };
  const raf = (fn) => {
    let id = requestAnimationFrame(function tick(now) { if (fn(now) !== false) id = requestAnimationFrame(tick); });
    onLeave(() => cancelAnimationFrame(id));
  };

  /* Lienzo nítido: tamaño CSS fijo en píxeles del escenario, resolución ×2 */
  const canvas2d = (c) => {
    if (!c.dataset.w) { c.dataset.w = c.getAttribute('width'); c.dataset.h = c.getAttribute('height'); }
    const w = +c.dataset.w, h = +c.dataset.h;
    if (!c.dataset.ready) { c.style.width = w + 'px'; c.style.height = h + 'px'; c.width = w * 2; c.height = h * 2; c.dataset.ready = 1; }
    const x = c.getContext('2d'); x.setTransform(2, 0, 0, 2, 0, 0); return [x, w, h];
  };
  const FONT = '"Instrument Sans", system-ui, sans-serif';
  const cls = (el, on, ...names) => names.forEach((n) => el.classList.toggle(n, on));

  /* Paso a paso sobre una lista de elementos: act en el actual, done en los anteriores */
  const steps = (els, wires = [], gap = 900, hold = 2200) => {
    const reset = () => { els.forEach((e) => e.classList.remove('act', 'ok', 'done')); wires.forEach((w) => w.classList.remove('act', 'ok')); };
    onLeave(reset);
    const seq = [[0, reset]];
    els.forEach((e, i) => {
      seq.push([300 + i * gap, () => {
        if (i) { els[i - 1].classList.replace('act', 'ok'); els[i - 1].classList.add('done'); if (wires[i - 1]) wires[i - 1].classList.replace('act', 'ok'); }
        e.classList.add('act'); if (wires[i]) wires[i].classList.add('act');
      }]);
    });
    seq.push([300 + els.length * gap, () => { const l = els[els.length - 1]; l.classList.replace('act', 'ok'); l.classList.add('done'); }]);
    loop(seq, 300 + els.length * gap + hold);
  };

  /* Punto que recorre un conector */
  const travel = (path, dot, dur) => {
    const L = path.getTotalLength(), t0 = performance.now();
    raf((now) => {
      const p = Math.min(1, (now - t0) / dur), e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      const pt = path.getPointAtLength(e * L);
      dot.setAttribute('cx', pt.x); dot.setAttribute('cy', pt.y);
      return p < 1;
    });
  };

  /* Cifra que sube hasta su valor. Anima el primer número distinto de cero del texto
     («49 de 50», «0 de 2352», «0,887») y respeta la coma decimal y el signo menos. */
  const countText = (el, dur = 1100, delay = 0, done) => {
    if (!el) return;
    if (el.dataset.txt == null) el.dataset.txt = el.textContent;
    const txt = el.dataset.txt, parts = txt.split(/(−?\d+(?:,\d+)?)/), from = +(el.dataset.from || 0);
    const val = (s) => parseFloat(s.replace('−', '-').replace(',', '.'));
    const k = parts.findIndex((s, i) => i % 2 && val(s) !== 0);
    onLeave(() => (el.textContent = txt));
    if (k < 0 || reduced) { el.textContent = txt; if (done) later(done, delay); return; }
    const v = val(parts[k]), dec = (parts[k].split(',')[1] || '').length;
    const draw = (e) => { const c = from + (v - from) * e, r = Math.abs(c).toFixed(dec); const q = parts.slice(); q[k] = (c < 0 && +r ? '−' : '') + r.replace('.', ','); return q.join(''); };
    el.textContent = draw(0);
    later(() => {
      const t0 = performance.now();
      raf((now) => { const p = Math.min(1, (now - t0) / dur); el.textContent = p < 1 ? draw(1 - Math.pow(1 - p, 3)) : txt; if (p >= 1 && done) done(); return p < 1; });
    }, delay);
  };

  const hit = (el, cls) => { if (!el) return; el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); onLeave(() => el.classList.remove(cls)); };

  /* Detector que busca una cara y no la encuentra: saltos de la caja por la foto */
  const seekFace = (box, t) => {
    const P = [[18, 8, 52, 40], [40, 30, 46, 36], [8, 44, 50, 34], [30, 14, 58, 46], [24, 22, 52, 44]];
    onLeave(() => box.classList.remove('on', 'fail'));
    P.forEach(([l, tp, w, h], i) => later(() => {
      Object.assign(box.style, { left: l + '%', top: tp + '%', width: w + '%', height: h + '%' });
      box.classList.add('on');
    }, t + i * 230));
    later(() => box.classList.add('fail'), t + P.length * 230);
  };

  /* Veredicto por tarjeta: la lectura recorre la foto, el medidor se llena y cae el sello */
  const judge = (gap) => {
    const cards = $$('.slide.on .pair');
    const bars = (c) => $$('.meter.seq b', c);
    onLeave(() => cards.forEach((c) => {
      $$('.shot', c).forEach((e) => e.classList.remove('scanning'));
      $$('.stamp', c).forEach((e) => e.classList.remove('in'));
      bars(c).forEach((b) => (b.style.width = b.dataset.v + '%'));
    }));
    onLeave(() => cards.forEach((c) => c.classList.remove('hit')));
    cards.forEach((c, i) => {
      const t = 400 + i * gap;
      bars(c).forEach((b) => (b.style.width = '0'));
      $$('.cnt', c).forEach((e) => countText(e, 1000, t + 650));
      later(() => $$('.shot', c).forEach((e) => e.classList.add('scanning')), t);
      const sk = $('.seek', c); if (sk) seekFace(sk, t + 80);
      later(() => bars(c).forEach((b) => (b.style.width = b.dataset.v + '%')), t + 650);
      later(() => $$('.meter.seq', c).forEach((m) => { if (+$('b', m).dataset.v >= 40.6) hit(m, 'cross'); }), t + 1050);
      later(() => { $$('.stamp', c).forEach((e) => e.classList.add('in')); hit(c, 'jolt'); c.classList.add('hit'); }, t + 1550);
    });
  };

  /* ---------------- Escenas 3D en lienzo ---------------- */
  function conv(c) {
    const [x, W, H] = canvas2d(c), t0 = performance.now();
    const a = new Image(), b = new Image(); a.src = c.dataset.src || 'img/det_maeb.jpg'; b.src = c.dataset.edge || 'img/maeb_bordes.png';
    const K = 36, S = 18, cols = Math.floor((W - K) / S) + 1, rows = Math.floor((H - K) / S) + 1, N = cols * rows, T = 22;
    raf((t) => {
      if (!a.naturalWidth || !b.naturalWidth) return; /* sin cargar o rota */
      const i = Math.floor((t - t0) / T) % (N + 70), j = Math.min(i, N - 1), r = Math.floor(j / cols), q = j % cols;
      x.clearRect(0, 0, W, H); x.drawImage(a, 0, 0, W, H);
      x.save(); x.beginPath();
      if (i >= N) x.rect(0, 0, W, H);
      else { x.rect(0, 0, W, r * S + K / 2); x.rect(0, r * S + K / 2, q * S + K / 2, S); }
      x.clip(); x.drawImage(b, 0, 0, W, H); x.restore();
      if (i < N) {
        const px = q * S, py = r * S;
        x.fillStyle = 'rgba(224,185,180,.35)'; x.fillRect(px, py, K, K);
        x.strokeStyle = '#123624'; x.lineWidth = 3; x.strokeRect(px, py, K, K); x.lineWidth = 1;
        for (let k = 1; k < 3; k++) { x.beginPath(); x.moveTo(px + k * K / 3, py); x.lineTo(px + k * K / 3, py + K); x.moveTo(px, py + k * K / 3); x.lineTo(px + K, py + k * K / 3); x.stroke(); }
      }
    });
  }

  function pyramid(c) {
    const [x, W, H] = canvas2d(c);
    const L = [
      { n: 'P3', m: 'paso de 8 px', a: '16 y 32 px', s: 400, g: 16, f: .12, o: [-.26, .2] },
      { n: 'P4', m: 'paso de 16 px', a: '64 y 128 px', s: 290, g: 8, f: .3, o: [.18, -.14] },
      { n: 'P5', m: 'paso de 32 px', a: '256 y 512 px', s: 180, g: 4, f: .62, o: [0, 0] }];
    const STEP = 165; let a = 0; const TOP = STEP * (L.length - 1);
    const P = (px, py, pz, cx, cy) => { const ca = Math.cos(a), sa = Math.sin(a); const X = px * ca - pz * sa, Z = px * sa + pz * ca; return [cx + X, cy - py + Z * .42]; };
    const poly = (p) => { x.beginPath(); x.moveTo(p[0][0], p[0][1]); for (let i = 1; i < p.length; i++) x.lineTo(p[i][0], p[i][1]); x.closePath(); };
    const sq = (cx, cy, y, ox, oz, h) => [P(ox - h, y, oz - h, cx, cy), P(ox + h, y, oz - h, cx, cy), P(ox + h, y, oz + h, cx, cy), P(ox - h, y, oz + h, cx, cy)];
    raf((t) => {
      x.clearRect(0, 0, W, H); a = .62 + .32 * Math.sin(t * .00022);
      const cx = W * .66, cy = H * .8;
      x.setLineDash([6, 8]); x.strokeStyle = 'rgba(21,23,26,.25)'; x.lineWidth = 2;
      let p0 = P(0, 0, 0, cx, cy), p1 = P(0, TOP, 0, cx, cy); x.beginPath(); x.moveTo(p0[0], p0[1]); x.lineTo(p1[0], p1[1]); x.stroke(); x.setLineDash([]);
      L.forEach((l, i) => {
        const y = i * STEP, h = l.s / 2, cor = sq(cx, cy, y, 0, 0, h);
        x.fillStyle = `rgba(18,54,36,${.10 + i * .035})`; poly(cor); x.fill();
        x.strokeStyle = 'rgba(18,54,36,.85)'; x.lineWidth = 2.5; x.stroke();
        x.strokeStyle = 'rgba(18,54,36,.2)'; x.lineWidth = 1;
        for (let k = 1; k < l.g; k++) {
          const u = -h + k * l.s / l.g, A = P(u, y, -h, cx, cy), B = P(u, y, h, cx, cy), C = P(-h, y, u, cx, cy), E = P(h, y, u, cx, cy);
          x.beginPath(); x.moveTo(A[0], A[1]); x.lineTo(B[0], B[1]); x.moveTo(C[0], C[1]); x.lineTo(E[0], E[1]); x.stroke();
        }
        const pu = .55 + .45 * Math.sin(t * .003 - i * .9), ah = l.s * l.f / 2;
        const an = sq(cx, cy, y + 1, l.o[0] * l.s, l.o[1] * l.s, ah);
        x.fillStyle = `rgba(224,185,180,${.45 + .45 * pu})`; poly(an); x.fill(); x.strokeStyle = '#8E5A53'; x.lineWidth = 2.5; x.stroke();
        const lp = P(-h, y, h, cx, cy), ty = cy - y + 4;
        x.strokeStyle = 'rgba(21,23,26,.25)'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(250, ty); x.lineTo(lp[0] - 8, lp[1]); x.stroke();
        x.textAlign = 'left'; x.fillStyle = '#101411'; x.font = `700 24px ${FONT}`; x.fillText(`${l.n}  ${l.m}`, 0, ty - 6);
        x.fillStyle = '#8E5A53'; x.font = `600 21px ${FONT}`; x.fillText(`anclas de ${l.a}`, 0, ty + 24);
      });
      const ph = (t * .00035) % 1, d = P(0, TOP * (1 - ph), 0, cx, cy);
      x.fillStyle = 'rgba(18,54,36,.22)'; x.beginPath(); x.arc(d[0], d[1], 13, 0, 7); x.fill();
      x.fillStyle = '#123624'; x.beginPath(); x.arc(d[0], d[1], 6.5, 0, 7); x.fill();
    });
  }

  function sphere(c, onState) {
    const [x, W, H] = canvas2d(c);
    let s = 7; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    const g = () => { const u = rnd() || 1e-6, v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.2832 * v); };
    const nrm = (v) => { const l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; };
    const crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const COL = ['#123624', '#C49089', '#8E5A53', '#6E9A80'];
    const C = [nrm([1, .35, .2]), nrm([-.6, .5, .75]), nrm([-.3, -.7, -.6]), nrm([.25, .2, -1])];
    const ID = C.map((c0) => { const t = Math.abs(c0[0]) < .9 ? [1, 0, 0] : [0, 1, 0]; const e1 = nrm(crs(c0, t)), e2 = crs(c0, e1); const p = []; for (let i = 0; i < 46; i++) p.push([g(), g()]); return { c: c0, e1, e2, p }; });
    const rot = (v, yw, pt) => { const cy = Math.cos(yw), sy = Math.sin(yw); const X = v[0] * cy + v[2] * sy, Z = -v[0] * sy + v[2] * cy, Y = v[1]; const cp = Math.cos(pt), sp = Math.sin(pt); return [X, Y * cp - Z * sp, Y * sp + Z * cp]; };
    const SI = ID[0].p.reduce((b, p, i, A) => (Math.hypot(p[0], p[1]) < 2.2 && Math.hypot(p[0], p[1]) > Math.hypot(A[b][0], A[b][1]) ? i : b), 0);
    const t0 = performance.now();
    raf((now) => {
      const t = now - t0; x.clearRect(0, 0, W, H);
      const R = Math.min(W, H) * .44, cx = W / 2, cy = H / 2, yw = t * .00018, pt = .38;
      const tt = t % 12000, sm = (v) => { v = Math.max(0, Math.min(1, v)); return v * v * (3 - 2 * v); };
      const m = tt < 2500 ? 0 : tt < 4500 ? sm((tt - 2500) / 2000) : tt < 9500 ? 1 : sm(1 - (tt - 9500) / 2000);
      const on = tt >= 2500 && tt < 9500; if (onState) onState(on);
      const sp = .58 - .44 * m;
      x.strokeStyle = 'rgba(21,23,26,.18)'; x.lineWidth = 2; x.beginPath(); x.arc(cx, cy, R, 0, 7); x.stroke();
      x.lineWidth = 1; x.strokeStyle = 'rgba(21,23,26,.08)';
      for (let la = -60; la <= 60; la += 30) { x.beginPath(); for (let lo = 0; lo <= 360; lo += 6) { const r = la * Math.PI / 180, o = lo * Math.PI / 180; const q = rot([Math.cos(r) * Math.cos(o), Math.sin(r), Math.cos(r) * Math.sin(o)], yw, pt); const X = cx + q[0] * R, Y = cy - q[1] * R; lo ? x.lineTo(X, Y) : x.moveTo(X, Y); } x.stroke(); }
      for (let lo = 0; lo < 180; lo += 30) { x.beginPath(); for (let la = 0; la <= 360; la += 6) { const r = la * Math.PI / 180, o = lo * Math.PI / 180; const q = rot([Math.cos(r) * Math.cos(o), Math.sin(r), Math.cos(r) * Math.sin(o)], yw, pt); const X = cx + q[0] * R, Y = cy - q[1] * R; la ? x.lineTo(X, Y) : x.moveTo(X, Y); } x.stroke(); }
      const all = [];
      ID.forEach((d, k) => { d.p.forEach((p) => { const v = nrm([0, 1, 2].map((j) => d.c[j] + sp * (p[0] * d.e1[j] + p[1] * d.e2[j]))); all.push([rot(v, yw, pt), k, 0]); }); all.push([rot(d.c, yw, pt), k, 1]); });
      all.sort((a, b) => a[0][2] - b[0][2]);
      all.forEach(([q, k, centre]) => {
        const X = cx + q[0] * R, Y = cy - q[1] * R, f = .35 + .65 * (q[2] + 1) / 2;
        if (centre) { x.globalAlpha = Math.max(.3, f); x.strokeStyle = COL[k]; x.lineWidth = 3; x.beginPath(); x.moveTo(cx, cy); x.lineTo(X, Y); x.stroke(); x.fillStyle = COL[k]; x.beginPath(); x.arc(X, Y, 8, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 2.5; x.stroke(); }
        else { x.globalAlpha = f; x.fillStyle = COL[k]; x.beginPath(); x.arc(X, Y, 3.6 + 1.8 * f, 0, 7); x.fill(); }
      });
      x.globalAlpha = 1;
      const pr = (v) => { const q = rot(v, yw, pt); return [cx + q[0] * R, cy - q[1] * R]; };
      const d0 = ID[0], ps = d0.p[SI], vS = nrm([0, 1, 2].map((j) => d0.c[j] + sp * (ps[0] * d0.e1[j] + ps[1] * d0.e2[j])));
      const S = pr(vS), C0 = pr(d0.c), C1 = pr(ID[2].c), ang = (P) => Math.atan2(P[1] - cy, P[0] - cx);
      const arc = (a1, a2, r, col, dash, w) => { let d = a2 - a1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; x.strokeStyle = col; x.lineWidth = w; x.setLineDash(dash); x.beginPath(); x.arc(cx, cy, r, a1, a1 + d, d < 0); x.stroke(); x.setLineDash([]); return d; };
      x.strokeStyle = 'rgba(16,20,17,.55)'; x.lineWidth = 2; x.setLineDash([5, 5]); x.beginPath(); x.moveTo(cx, cy); x.lineTo(S[0], S[1]); x.stroke(); x.setLineDash([]);
      x.strokeStyle = '#101411'; x.lineWidth = 3; x.beginPath(); x.arc(S[0], S[1], 11, 0, 7); x.stroke();
      const aS = ang(S), d = arc(ang(C0), aS, 90, '#123624', [], 6);
      if (on) arc(aS, aS + Math.sign(d || 1) * .5, 90, '#123624', [8, 6], 6);
      arc(aS, ang(C1), 140, '#8E5A53', [], 6);
      x.font = `700 24px ${FONT}`; x.textAlign = 'left'; x.lineJoin = 'round';
      const lab = (a, r, txt, col) => { const X = Math.min(W - x.measureText(txt).width - 6, Math.max(6, cx + Math.cos(a) * r + 10)), Y = cy + Math.sin(a) * r + 8; x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 7; x.strokeText(txt, X, Y); x.fillStyle = col; x.fillText(txt, X, Y); };
      lab(aS + (on ? Math.sign(d || 1) * .5 : 0), 100, 'su clase', '#123624');
      lab(ang(C1), 150, 'otra clase', '#8E5A53');
    });
  }

  function fourier(c) {
    const [x, W, H] = canvas2d(c);
    const B = [1, .9, .8, .7, .6, .5], PH = [2.1, -1.3, 2.8, -2.4, 1.7, -3], X0 = .7, S = 7.2;
    const sig = (xx, A, T) => { let v = 0; for (let k = 0; k < 6; k++) v += A[k] * Math.cos((k + 1) * (xx - X0) + T[k]); return v; };
    const panel = (top, h, A, T, col) => {
      const l = 4, r = W - 4, mid = top + h * .55, amp = h * .36;
      x.strokeStyle = 'rgba(21,23,26,.22)'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(l, mid); x.lineTo(r, mid); x.stroke();
      const px0 = l + (X0 + Math.PI) / (2 * Math.PI) * (r - l);
      x.setLineDash([6, 7]); x.strokeStyle = 'rgba(21,23,26,.4)'; x.beginPath(); x.moveTo(px0, top + 6); x.lineTo(px0, top + h); x.stroke(); x.setLineDash([]);
      for (let k = 0; k < 6; k++) { x.strokeStyle = 'rgba(21,23,26,.08)'; x.lineWidth = 1.5; x.beginPath(); for (let i = 0; i <= 200; i++) { const xx = -Math.PI + i / 200 * 2 * Math.PI, y = mid - A[k] * Math.cos((k + 1) * (xx - X0) + T[k]) / 2.2 * amp, X = l + i / 200 * (r - l); i ? x.lineTo(X, y) : x.moveTo(X, y); } x.stroke(); }
      x.strokeStyle = 'rgba(21,23,26,.2)'; x.lineWidth = 3; x.beginPath(); for (let i = 0; i <= 300; i++) { const xx = -Math.PI + i / 300 * 2 * Math.PI, y = mid - sig(xx, B, [0, 0, 0, 0, 0, 0]) / S * amp * 1.6, X = l + i / 300 * (r - l); i ? x.lineTo(X, y) : x.moveTo(X, y); } x.stroke();
      x.strokeStyle = col; x.lineWidth = 4; x.beginPath(); for (let i = 0; i <= 300; i++) { const xx = -Math.PI + i / 300 * 2 * Math.PI, y = mid - sig(xx, A, T) / S * amp * 1.6, X = l + i / 300 * (r - l); i ? x.lineTo(X, y) : x.moveTo(X, y); } x.stroke();
    };
    const t0 = performance.now();
    raf((now) => {
      const s = (now - t0) * .001, h = (H - 64) / 2; x.clearRect(0, 0, W, H);
      const A = B.map((b, k) => b * (1 + .6 * Math.sin(s * (.7 + .21 * k) + k * 1.7)));
      const m = .5 - .5 * Math.cos(s * .8), T = PH.map((p) => p * m);
      panel(32, h, A, [0, 0, 0, 0, 0, 0], '#123624');
      panel(h + 64, h, B, T, '#8E5A53');
    });
  }

  /* Rejilla de parches que se separa en tokens (vista 3D) */
  function tokens(c) {
    const [x, W, H] = canvas2d(c);
    const img = $('#tokImg'); const N = 12, S = 456;
    const t0 = performance.now();
    raf((now) => {
      const t = (now - t0) / 1000, cyc = t % 9; x.clearRect(0, 0, W, H);
      let e = Math.min(1, Math.max(0, (cyc - 1) / 3)); if (cyc > 6.5) e = Math.max(0, 1 - (cyc - 6.5) / 2); e = e * e * (3 - 2 * e);
      const ang = -.55 * e, ca = Math.cos(ang), sa = Math.sin(ang), cs = S / N, tiles = [];
      for (let r = 0; r < N; r++) for (let k = 0; k < N; k++) {
        const idx = r * N + k, gx = -S / 2 + k * cs, gy = -S / 2 + r * cs;
        const col = idx % 24, row = Math.floor(idx / 24);
        const tx = -W * .47 + col * (W * .94 / 24), ty = -H * .36 + row * (H * .72 / 6);
        const X = gx + (tx - gx) * e, Y = gy + (ty - gy) * e, Z = 160 * Math.sin(Math.PI * e) * ((idx % 7) / 6 - .5);
        const Xr = X * ca - Z * sa, Zr = X * sa + Z * ca, f = 1100 / (1100 + Zr), sz = cs * f * (1 - .12 * e);
        tiles.push([Zr, W / 2 + Xr * f - sz / 2 + cs / 2, H / 2 + Y * f, sz]);
        tiles[tiles.length - 1].push(r, k);
      }
      tiles.sort((a, b) => b[0] - a[0]);
      tiles.forEach(([z, X, Y, sz, r, k]) => {
        if (img.complete && img.naturalWidth) x.drawImage(img, k * img.naturalWidth / N, r * img.naturalHeight / N, img.naturalWidth / N, img.naturalHeight / N, X, Y, sz - 2, sz - 2);
        x.strokeStyle = e > .5 ? 'rgba(18,54,36,.55)' : 'rgba(255,255,255,.75)'; x.lineWidth = 1.2; x.strokeRect(X, Y, sz - 2, sz - 2);
      });
    });
  }

  /* Diagrama por pasos: los elementos con data-s se encienden en orden */
  function diagram(svg) {
    const els = $$('[data-s]', svg), n = Math.max(...els.map((e) => +e.dataset.s));
    const reset = () => els.forEach((e) => e.classList.remove('on', 'cur'));
    onLeave(() => els.forEach((e) => e.classList.add('on')));
    const seq = [[0, reset]];
    for (let i = 1; i <= n; i++) seq.push([300 + (i - 1) * 1150, () => els.forEach((e) => {
      const k = +e.dataset.s; if (k === i) e.classList.add('on', 'cur'); else e.classList.remove('cur');
    })]);
    seq.push([300 + n * 1150, () => els.forEach((e) => e.classList.remove('cur'))]);
    loop(seq, 300 + n * 1150 + 3500);
  }

  /* ---------------- Escenas por diapositiva ---------------- */
  const scenes = {
    cover() {
      const f = $('#cov'), v = $('#covVec');
      const reset = () => { f.className = 'faceobj'; v.classList.remove('on'); };
      onLeave(reset); reset();
      later(() => f.classList.add('s-box'), 500);
      later(() => f.classList.add('s-lm'), 1400);
      later(() => f.classList.add('s-align'), 2600);
      later(() => f.classList.add('s-grid'), 3600);
      later(() => v.classList.add('on'), 4300);
    },
    modos() {
      const g = $$('#gal .gi'), q = $('#vq');
      const reset = () => { g.forEach((e) => e.classList.remove('act', 'best')); q.classList.remove('act', 'best'); };
      onLeave(reset);
      const seq = [[0, reset], [400, () => q.classList.add('act')], [1300, () => q.classList.replace('act', 'best')]];
      g.forEach((e, i) => seq.push([1600 + i * 220, () => { g.forEach((o) => o.classList.remove('act')); e.classList.add('act'); }]));
      seq.push([1600 + g.length * 220, () => { g.forEach((o) => o.classList.remove('act')); g[5].classList.add('best'); }]);
      loop(seq, 1600 + g.length * 220 + 2400);
    },
    pipeline() {
      const n = $$('#pipe .node'), w = $$('#pipeW path'), pk = $('#pipeDot');
      const reset = () => { n.forEach((e) => e.classList.remove('act', 'ok')); w.forEach((e) => e.classList.remove('act', 'ok')); pk.setAttribute('cx', -50); };
      onLeave(reset);
      const seq = [[0, () => { reset(); n[0].classList.add('act'); }]];
      w.forEach((wire, i) => {
        seq.push([500 + i * 1100, () => { wire.classList.add('act'); travel(wire, pk, 600); }]);
        seq.push([1100 + i * 1100, () => { n[i].classList.replace('act', 'ok'); wire.classList.replace('act', 'ok'); n[i + 1].classList.add('act'); }]);
      });
      seq.push([1100 + w.length * 1100, () => { n[n.length - 1].classList.replace('act', 'ok'); pk.setAttribute('cx', -50); }]);
      loop(seq, 1100 + w.length * 1100 + 2200);
    },
    crypto() { steps($$('#keyChain .st'), $$('#keyChain .ar'), 800, 2400); },
    detect() {
      const f = $('#det'), outs = $$('#detOuts .card');
      const reset = () => { f.className = 'faceobj'; outs.forEach((o) => o.classList.remove('pc')); };
      onLeave(reset);
      loop([[0, reset],
        [500, () => { f.classList.add('s-box'); outs[0].classList.add('pc'); outs[1].classList.add('pc'); }],
        [1700, () => { f.classList.add('s-lm'); outs[2].classList.add('pc'); }],
        [3000, () => { f.classList.add('s-align'); }],
        [4200, () => { f.classList.add('s-grid'); }]], 8000);
    },
    pyramid() { pyramid($('#cvPyr')); },
    sphere() {
      const pills = $$('.slide.on .mstate span');
      sphere($('#cvSph'), (on) => { pills[0].classList.toggle('on', !on); pills[1].classList.toggle('on', on); });
    },
    fourier() { fourier($('#cvFou')); },
    tokens() { tokens($('#cvTok')); },
    dia() { diagram($('.slide.on .dia')); },
    rf() { diagram($('.slide.on .dia')); conv($('#cvConv')); },
    sistema() {
      const f = $('#sysFace'), v = $('#sysVec'), n = $$('#pipe .node'), cmp = $('#cmp'), beam = $('#sysBeam'), res = $('#sysRes');
      const step = (i) => n.forEach((e, k) => { e.classList.toggle('act', k === i); e.classList.toggle('ok', k < i); });
      const reset = () => { f.className = 'faceobj'; v.classList.remove('on'); cmp.classList.remove('s1', 's2', 's3', 's4'); beam.style.opacity = 0; res.classList.remove('on'); step(0); };
      onLeave(reset);
      loop([[0, reset], [700, () => { step(1); f.classList.add('s-box'); }], [1500, () => f.classList.add('s-lm')],
        [2500, () => { step(2); f.classList.add('s-align'); }], [3300, () => f.classList.add('s-grid')],
        [4100, () => { step(3); v.classList.add('on'); }],
        [5900, () => { step(4); beam.style.opacity = 1; cmp.classList.add('s1'); }],
        [6600, () => cmp.classList.add('s2')], [7300, () => cmp.classList.add('s3')],
        [9300, () => { cmp.classList.add('s4'); step(5); }], [10000, () => res.classList.add('on')]]);
    },
    cycle() {
      const fr = $$('.slide.on .cyc > *'); let i = 0;
      const show = () => { fr.forEach((f, k) => f.classList.toggle('cur', k === i)); i = (i + 1) % fr.length; };
      show(); every(show, 1700); onLeave(() => fr.forEach((f, k) => f.classList.toggle('cur', k === 0)));
    },
    ablation() { steps($$('#abl .st'), $$('#abl .ar'), 900, 2600); },
    align() {
      const c = $('#cvAlign'), rows = $$('.slide.on .stepr');
      const [x, W, H] = canvas2d(c), img = new Image(); img.src = 'img/det_maeb.jpg';
      const P = [[225.4, 318.9], [407.6, 340.7], [323.0, 389.9], [230.4, 527.0], [367.9, 545.4]];
      const D = [[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]];
      const C = [310.86, 424.38], DC = [56.0262, 71.9008], TH = -6.0239 * Math.PI / 180, A0 = 20 * Math.PI / 180, SF = .19272;
      const F = 336, Z = F / 112, fx = W - F - 20, fy = (H - F) / 2, p0 = .8, Q0 = [210, 300], QF = [fx + Z * DC[0], fy + Z * DC[1]];
      const EYE = Math.hypot(D[1][0] - D[0][0], D[1][1] - D[0][1]) * Z;
      const cl = (v) => Math.max(0, Math.min(1, v)), ez = (v) => { v = cl(v); return v < .5 ? 4 * v * v * v : 1 - Math.pow(-2 * v + 2, 3) / 2; };
      const st = [1000, 4200, 7400], dur = 2000, CROP = 10400, PER = 14000, t0 = performance.now();
      const rose = '#8E5A53', green = '#123624';
      const arrow = (x1, y1, x2, y2, col) => { const a = Math.atan2(y2 - y1, x2 - x1); x.strokeStyle = col; x.fillStyle = col; x.lineWidth = 3.5; x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2 - 12 * Math.cos(a), y2 - 12 * Math.sin(a)); x.stroke(); x.beginPath(); x.moveTo(x2, y2); x.lineTo(x2 - 18 * Math.cos(a - .4), y2 - 18 * Math.sin(a - .4)); x.lineTo(x2 - 18 * Math.cos(a + .4), y2 - 18 * Math.sin(a + .4)); x.closePath(); x.fill(); };
      onLeave(() => rows.forEach((r) => r.classList.remove('on')));
      raf((now) => {
        if (!img.naturalWidth) return; /* sin cargar o rota */
        const T = reduced ? CROP + 2000 : (now - t0) % PER;
        const k1 = ez((T - st[0]) / dur), k2 = ez((T - st[1]) / dur), k3 = ez((T - st[2]) / dur), kc = cl((T - CROP) / 900);
        const ph = T >= CROP ? -1 : T >= st[2] - 400 ? 2 : T >= st[1] - 400 ? 1 : T >= st[0] - 400 ? 0 : -1;
        rows.forEach((r, i) => r.classList.toggle('on', i === ph));
        const ang = A0 + (TH - A0) * k1, sc = p0 * Math.pow(Z * SF / p0, k2), Q = [Q0[0] + (QF[0] - Q0[0]) * k3, Q0[1] + (QF[1] - Q0[1]) * k3];
        const map = ([px, py]) => { const dx = (px - C[0]) * sc, dy = (py - C[1]) * sc; return [Q[0] + dx * Math.cos(ang) - dy * Math.sin(ang), Q[1] + dx * Math.sin(ang) + dy * Math.cos(ang)]; };
        x.clearRect(0, 0, W, H);
        x.save(); x.translate(Q[0], Q[1]); x.rotate(ang); x.scale(sc, sc); x.translate(-C[0], -C[1]); x.drawImage(img, 0, 0); x.restore();
        if (kc > 0) { x.save(); x.beginPath(); x.rect(0, 0, W, H); x.rect(fx, fy, F, F); x.fillStyle = `rgba(255,255,255,${kc})`; x.fill('evenodd'); x.restore(); }
        const e0 = map(P[0]), e1 = map(P[1]), mx = (e0[0] + e1[0]) / 2, my = (e0[1] + e1[1]) / 2;
        if (ph === 0) {
          const ux = e1[0] - e0[0], uy = e1[1] - e0[1], L = Math.hypot(ux, uy), m = 80 / L;
          x.setLineDash([8, 6]); x.lineWidth = 3;
          x.strokeStyle = green; x.beginPath(); x.moveTo(mx - L / 2 - 80, my); x.lineTo(mx + L / 2 + 80, my); x.stroke();
          x.strokeStyle = rose; x.beginPath(); x.moveTo(e0[0] - ux * m, e0[1] - uy * m); x.lineTo(e1[0] + ux * m, e1[1] + uy * m); x.stroke(); x.setLineDash([]);
          x.strokeStyle = rose; x.lineWidth = 3; x.beginPath(); x.arc(mx, my, L / 2 + 50, 0, Math.atan2(uy, ux), Math.atan2(uy, ux) > 0); x.stroke();
        }
        if (ph === 1) {
          const L = Math.hypot(e1[0] - e0[0], e1[1] - e0[1]), y1 = my - 46, y2 = my - 74;
          const br = (w, y, col, dash) => { x.strokeStyle = col; x.lineWidth = 3.5; x.setLineDash(dash); x.beginPath(); x.moveTo(mx - w / 2, y); x.lineTo(mx + w / 2, y); x.moveTo(mx - w / 2, y - 10); x.lineTo(mx - w / 2, y + 10); x.moveTo(mx + w / 2, y - 10); x.lineTo(mx + w / 2, y + 10); x.stroke(); x.setLineDash([]); };
          br(L, y1, rose, []); br(EYE, y2, green, [8, 6]);
        }
        if (ph === 2) {
          const cc = map(C); arrow(cc[0], cc[1], QF[0], QF[1], rose);
          x.strokeStyle = green; x.lineWidth = 3; x.beginPath(); x.arc(QF[0], QF[1], 9, 0, 7); x.stroke();
        }
        x.strokeStyle = green; x.lineWidth = 2.5; x.setLineDash([10, 7]); x.strokeRect(fx, fy, F, F); x.setLineDash([]);
        D.forEach(([dx, dy]) => { x.strokeStyle = rose; x.lineWidth = 3; x.beginPath(); x.arc(fx + Z * dx, fy + Z * dy, 24, 0, 7); x.stroke(); });
        P.forEach((pt) => { const [X, Y] = map(pt); x.fillStyle = green; x.beginPath(); x.arc(X, Y, 7.5, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 2.5; x.stroke(); });
        x.fillStyle = '#101411'; x.font = `600 20px ${FONT}`; x.textAlign = 'left'; x.fillText('Plantilla de 112 × 112 px', fx, fy + F + 32);
      });
    },
    calib() {
      scenes.umbral();
      const c = $('#cvMat'), M = JSON.parse(c.dataset.m), n = 50;
      const [x, W] = canvas2d(c), cs = W / n, t0 = performance.now();
      const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k));
      const low = [246, 233, 231], mid = [196, 144, 137], hi = [18, 54, 36];
      raf((now) => {
        const t = (now - t0) % 10000, grow = Math.min(1, t / 2600), tau = Math.max(0, Math.min(1, (t - 3600) / 2200)) * .406;
        x.clearRect(0, 0, W, W + 40);
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
          if ((i + j) / (2 * n - 2) > grow) continue;
          const v = M[i * n + j];
          let col = v >= .406 ? hi : mix([255, 255, 255], mid, Math.max(0, v) / .406);
          if (v < tau) col = low;
          x.fillStyle = `rgb(${col})`; x.fillRect(j * cs, i * cs, cs - .6, cs - .6);
        }
        const y = W + 22;
        x.strokeStyle = '#C9CEC5'; x.lineWidth = 3; x.beginPath(); x.moveTo(0, y); x.lineTo(W, y); x.stroke();
        x.strokeStyle = '#123624'; x.beginPath(); x.moveTo(0, y); x.lineTo(W * tau, y); x.stroke();
        x.fillStyle = '#101411'; x.beginPath(); x.arc(W * tau, y, 7, 0, 7); x.fill();
      });
    },
    umbral() {
      const s = $('#umb');
      const reset = () => s.classList.remove('s1', 's2', 's3');
      onLeave(reset); reset();
      later(() => s.classList.add('s1'), 300); later(() => s.classList.add('s2'), 1100); later(() => s.classList.add('s3'), 2000);
    },
    scores() {
      const rows = ['ctrl', 'gen', 'unk', 'imp'];
      const all = $$('#scores .sdot'); const anns = $$('#scoresAnn .ann');
      const reset = () => { all.forEach((d) => d.classList.add('off')); anns.forEach((a) => (a.style.opacity = 0)); };
      onLeave(() => { all.forEach((d) => d.classList.add('off')); anns.forEach((a) => { a.style.transition = ''; a.style.opacity = ''; }); });
      reset();
      let seed = 3; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
      all.forEach((d) => later(() => d.classList.remove('off'), 300 + rnd() * 2600));
      later(() => anns.forEach((a) => { a.style.transition = 'opacity .4s'; a.style.opacity = 1; }), 3800);
    },
    design() { $$('.slide.on .cnt').forEach((e, i) => countText(e, 1500, 150 + i * 140, () => hit(e, 'punch'))); },
    results() {
      const rows = $$('.slide.on tr.rw'), hl = rows.find((r) => r.classList.contains('hl')), gap = 380;
      onLeave(() => rows.forEach((r) => r.classList.remove('in', 'sweep')));
      rows.forEach((r, i) => {
        later(() => r.classList.add('in'), 250 + i * gap);
        $$('.cnt', r).forEach((e) => countText(e, 900, 250 + i * gap));
      });
      if (hl) { later(() => hl.classList.add('sweep'), 250 + rows.length * gap + 250); later(() => $$('.cnt', hl).forEach((e) => hit(e, 'punch')), 250 + rows.length * gap + 900); }
    },
    impost() { judge(1250); },
    errors() { judge(950); },
    adv() {
      const w = $('.slide.on .wipe'), d = $('.slide.on .diffimg'), tag = $('.slide.on .idtag'), row = w.closest('.abs');
      onLeave(() => { w.classList.remove('in'); d.classList.remove('in'); tag.classList.remove('flip'); });
      later(() => w.classList.add('in'), 700);
      later(() => hit(tag, 'glitch'), 2250);
      later(() => { tag.classList.add('flip'); hit(w, 'flashing'); hit(row, 'jolt'); }, 2550);
      later(() => d.classList.add('in'), 2750);
      countText($('.slide.on b.cnt'), 1400, 2550);
    },
    copy() {
      const v = $$('.slide.on .verdict'), gap = 800;
      onLeave(() => v.forEach((e) => e.classList.remove('in')));
      v.forEach((e, i) => later(() => { e.classList.add('in'); if (i) hit(e.parentElement, 'jolt'); }, 900 + i * gap));
      const n = $('.slide.on p.cnt');
      countText(n, 1300, 900 + v.length * gap + 150, () => hit(n, 'punch'));
    },
    concl() {
      const items = $$('.slide.on .rvl .li2'), f = $('#concFace');
      const reset = () => { items.forEach((e) => e.classList.remove('in')); f.className = 'faceobj'; };
      onLeave(reset); reset();
      items.forEach((e, i) => later(() => e.classList.add('in'), 250 + i * 600));
      later(() => f.classList.add('s-box'), 500);
      later(() => f.classList.add('s-lm'), 1400);
      later(() => f.classList.add('s-align'), 2600);
      later(() => f.classList.add('s-grid'), 3600);
    }
  };

  /* Medidores: se rellenan al entrar */
  const reveal = (slide) => {
    const cs = $$('.cover', slide);
    cs.forEach((c) => c.classList.remove('off'));
    cs.forEach((c) => later(() => c.classList.add('off'), +c.dataset.t || 1200));
  };
  const fillMeters = (slide) => {
    const ms = $$('.meter:not(.seq) b', slide);
    ms.forEach((b) => (b.style.width = '0'));
    later(() => ms.forEach((b, i) => later(() => (b.style.width = b.dataset.v + '%'), i * 160)), 450);
  };

  /* Separador de bloque: círculo que se abre desde el centro */
  const portal = $('#portal');
  const playPortal = () => {
    const a = portal.animate([
      { clipPath: 'circle(0% at 50% 50%)' }, { clipPath: 'circle(75% at 50% 50%)', offset: .55 },
      { clipPath: 'circle(75% at 50% 50%)', opacity: 1, offset: .7 }, { clipPath: 'circle(75% at 50% 50%)', opacity: 0 }
    ], { duration: 1300, easing: 'cubic-bezier(.2,0,0,1)' });
    onLeave(() => a.cancel());
  };

  slides.forEach(() => $('#progress').insertAdjacentHTML('beforeend', '<i><b></b></i>'));
  const pills = $$('#progress b');

  let cur = -1; const notesBox = $('#notes'), t0 = Date.now();
  function go(n, instant = false) {
    n = Math.max(0, Math.min(slides.length - 1, n));
    if (n === cur) return;
    const back = n < cur, prev = slides[cur], next = slides[n];
    clearScene();
    slides.forEach((s) => s.classList.remove('back', 'out'));
    if (prev) {
      prev.classList.remove('on'); prev.classList.add('out');
      if (back) prev.classList.add('back');
      later(() => prev.classList.remove('out', 'back'), 320);
    }
    const viaPortal = next.hasAttribute('data-section') && !back && !instant && cur >= 0;
    next.style.setProperty('--d', viaPortal ? '700ms' : '0ms');
    if (back) { next.classList.add('back'); void next.offsetWidth; }
    /* Al volver a una diapositiva, lo que quedó a medias de la visita anterior vuelve a su estado
       inicial sin transición; la entrada de los elementos .a se anima igual */
    next.classList.add('snap');
    $$('.dia [data-s]', next).forEach((e) => e.classList.remove('on', 'cur'));
    next.classList.add('on');
    void next.offsetWidth;
    requestAnimationFrame(() => requestAnimationFrame(() => next.classList.remove('snap')));
    cur = n;
    body.classList.toggle('bare', next.hasAttribute('data-bare'));
    const cr = $('#crumbText'); if (cr) cr.textContent = next.dataset.crumb || '';
    pills.forEach((p, i) => { p.style.transform = `scaleX(${i <= n ? 1 : 0})`; });
    $('#counter').textContent = `${n + 1} / ${slides.length}`;
    const note = $('.notes', next);
    notesBox.innerHTML = `<span class="clock" id="clock"></span>${note ? note.innerHTML : ''}`;
    history.replaceState(null, '', '#' + (n + 1));
    if (viaPortal) playPortal();
    fillMeters(next); reveal(next);
    const sc = next.dataset.scene;
    if (sc && scenes[sc]) later(() => scenes[sc](), reduced ? 0 : (viaPortal ? 900 : 300));
  }

  addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(k)) { e.preventDefault(); go(cur + 1); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(k)) { e.preventDefault(); go(cur - 1); }
    else if (k === 'Home') go(0);
    else if (k === 'End') go(slides.length - 1);
    else if (k === 'f' || k === 'F') {
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else document.documentElement.requestFullscreen().catch(() => {});
    } else if (k === 'n' || k === 'N') body.classList.toggle('notes-on');
    else if (k === 'r' || k === 'R') { const c = cur; cur = -1; go(c, true); }
  });
  addEventListener('click', (e) => { if (!e.target.closest('#notes')) go(cur + (e.clientX > innerWidth / 3 ? 1 : -1)); });
  let sx = null;
  addEventListener('touchstart', (e) => { sx = e.touches[0].clientX; }, { passive: true });
  addEventListener('touchend', (e) => {
    if (sx === null) return;
    const dx = e.changedTouches[0].clientX - sx; sx = null;
    if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1));
  });
  addEventListener('hashchange', () => { const h = parseInt(location.hash.slice(1), 10); if (Number.isFinite(h) && h - 1 !== cur) go(h - 1); });
  setInterval(() => {
    const c = $('#clock'); if (!c) return;
    const s = Math.floor((Date.now() - t0) / 1000);
    c.textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
  }, 500);

  if (window.renderMathInElement) renderMathInElement(stage, { delimiters: [{ left: '\\[', right: '\\]', display: true }, { left: '\\(', right: '\\)', display: false }], throwOnError: false });
  const start = () => { const h = parseInt(location.hash.slice(1), 10); go(Number.isFinite(h) ? h - 1 : 0, true); };
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(start);
})();
