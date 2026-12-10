// Tonight's variation: piano roll + a small Web Audio synth. Data: variation.json (scripts/nightly.py).
(() => {
  "use strict";
  const TICK = 0.15; // seconds per sixteenth (100 BPM), same as the README svg
  const $ = (id) => document.getElementById(id);
  const canvas = $("roll");
  const g = canvas.getContext("2d");
  let piece = null;
  let ctx = null;
  let playing = null; // {which, t0, voices}

  const midiHz = (m) => 440 * Math.pow(2, (m - 69) / 12);
  const pitched = (evs) => evs.filter((e) => e[2] !== null);
  const total = () => Math.max(...piece.variation.map(([s, d]) => s + d));

  function draw(headTick) {
    const W = canvas.width, H = canvas.height, L = 24, R = W - 24, T = 20, B = H - 20;
    const all = pitched(piece.theme.concat(piece.variation)).map((e) => e[2]);
    const lo = Math.min(...all) - 1, hi = Math.max(...all) + 1;
    const row = (B - T) / (hi - lo + 1), xs = (R - L) / total();
    const x = (t) => L + t * xs, y = (p) => T + (hi - p) * row;
    g.clearRect(0, 0, W, H);
    g.strokeStyle = "#1c2330";
    for (let m = 0; m <= total(); m += piece.ticks_per_measure) {
      g.beginPath(); g.moveTo(x(m), T); g.lineTo(x(m), B); g.stroke();
    }
    g.strokeStyle = "rgba(139,148,158,.45)";
    for (const [s, d, p] of pitched(piece.theme)) g.strokeRect(x(s), y(p), d * xs, row);
    const grad = g.createLinearGradient(L, 0, R, 0);
    grad.addColorStop(0, "#a371f7"); grad.addColorStop(0.5, "#f778ba"); grad.addColorStop(1, "#39d0d8");
    for (const [s, d, p] of pitched(piece.variation)) {
      const lit = headTick !== null && headTick >= s && headTick < s + d && playing && playing.which === "variation";
      g.globalAlpha = lit ? 1 : 0.6;
      g.fillStyle = grad;
      g.fillRect(x(s) + 1, y(p) + 1, Math.max(1, d * xs - 2), row - 2);
    }
    g.globalAlpha = 1;
    if (headTick !== null) {
      g.strokeStyle = "#f0f6fc"; g.lineWidth = 2;
      g.beginPath(); g.moveTo(x(headTick), T - 6); g.lineTo(x(headTick), B + 6); g.stroke();
      g.lineWidth = 1;
    }
  }

  function voice(out, freq, t0, dur, vel) {
    const env = ctx.createGain();
    env.gain.setValueAtTime(0, t0);
    env.gain.linearRampToValueAtTime(vel, t0 + 0.01);
    env.gain.exponentialRampToValueAtTime(vel * 0.35, t0 + Math.min(0.3, dur * 0.9 + 0.02));
    env.gain.setValueAtTime(vel * 0.35, t0 + dur);
    env.gain.exponentialRampToValueAtTime(0.0001, t0 + dur + 0.12);
    env.connect(out);
    const oscs = [["triangle", 1, 1], ["sine", 2, 0.25]].map(([type, mul, amp]) => {
      const o = ctx.createOscillator(), a = ctx.createGain();
      o.type = type; o.frequency.value = freq * mul; a.gain.value = amp;
      o.connect(a).connect(env); o.start(t0); o.stop(t0 + dur + 0.2);
      return o;
    });
    return oscs;
  }

  function stop() {
    if (playing) playing.voices.forEach((o) => { try { o.stop(); } catch (_) { /* already stopped */ } });
    playing = null;
    draw(null);
  }

  function play(which) {
    stop();
    ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
    const bus = ctx.createGain();
    bus.gain.value = 0.22;
    bus.connect(ctx.destination);
    const t0 = ctx.currentTime + 0.08;
    const voices = [];
    for (const [s, d, p] of pitched(piece[which])) voices.push(...voice(bus, midiHz(p), t0 + s * TICK, d * TICK, 0.9));
    playing = { which, t0, voices };
    const end = total();
    const frame = () => {
      if (!playing || playing.t0 !== t0) return;
      const tick = (ctx.currentTime - t0) / TICK;
      if (tick >= end) { stop(); return; }
      draw(Math.max(0, tick));
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }

  fetch("variation.json", { cache: "no-store" })
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((data) => {
      piece = data;
      $("date").textContent = piece.date;
      $("params").textContent =
        `K=${piece.K} · τ=${piece.tau.toFixed(1)} · seed ${piece.seed} · ${piece.contributions} contributions this week`;
      ["play-var", "play-theme", "stop"].forEach((id) => { $(id).disabled = false; });
      $("play-var").onclick = () => play("variation");
      $("play-theme").onclick = () => play("theme");
      $("stop").onclick = stop;
      draw(null);
    })
    .catch(() => { $("params").textContent = "tonight's piece is still being written. try again later."; });
})();
