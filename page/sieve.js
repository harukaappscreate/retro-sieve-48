// The spiral, the prime factors, and the currents, calculated like the circuit: 5 V, 2.2k, a blue lamp, and a diode to each line
export function spiral(N) { const at = new Map(); let x = N >> 1, y = x, n = 1, dx = 1, dy = 0, leg = 1; at.set(1, [x, y]); while (n < N * N) { for (let k = 0; k < 2; k++) { for (let i = 0; i < leg && n < N * N; i++) { n++; x += dx; y += dy; at.set(n, [x, y]); } [dx, dy] = [dy, -dx]; } leg++; } return at; }      // column, row. Against the clock
export const split = n => { const o = []; for (let q = 2; n > 1; q++) while (n % q === 0) { o.push(q); n /= q; } return o; };
export const isPrime = n => n > 1 && split(n).length === 1;
const VT = .025865, solveV = f => { let a = 0, b = 5; for (let i = 0; i < 60; i++) { const m = (a + b) / 2; f(m) > 0 ? b = m : a = m; } return a; };
const diode = (v, IS, N, RS) => { let a = 0, b = v; for (let i = 0; i < 50; i++) { const m = (a + b) / 2; m + RS * IS * (Math.exp(m / N / VT) - 1) > v ? b = m : a = m; } return IS * (Math.exp(a / N / VT) - 1); };
const blue = v => diode(v, 2.6e-21, 2.5, 23), note = v => diode(v, 2.52e-9, 1.752, .568), R = 2200;
const LIT = (() => { const v = solveV(v => blue(v) - (5 - v) / R); return (5 - v) / R * 1000; })();
export function currents(nums, primes, on) {                        // milliampere: one lit lamp, one dark one, each line, the whole board
  const active = primes.filter((_, i) => on[i]), F = nums.map(n => active.filter(q => n % q === 0 && n !== q)); let line = {}, total, lit; primes.forEach(q => line[q] = 0);
  for (let t = 0; t < 7; t++) { const w = {}; primes.forEach(q => w[q] = 0); total = lit = 0;      // 0.67 ohm: the copper of a line and its switch. A few rounds are enough
    for (const f of F) { if (!f.length) { total += LIT; lit++; continue; } const u = f.map(q => line[q] * .67e-3), v = solveV(v => u.reduce((s, a) => s + (v > a ? note(v - a) : 0), 0) - (5 - v) / R); total += (5 - v) / R * 1000; f.forEach((q, i) => w[q] += v > u[i] ? note(v - u[i]) * 1000 : 0); } line = w; if (!active.length) break; }
  return { lit, total, line, one: LIT }; }
