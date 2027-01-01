// Thins many meshes with meshoptimizer: node simp.cjs <prefix>   (prefix.in + prefix.json -> prefix.out + prefix.res.json), called by common.thin
const fs = require('fs'), path = require('path'), f = process.argv[2];
(async () => {
  const { MeshoptSimplifier: S } = await import(path.join(process.env.MOPT || path.join(__dirname, '../../work/fushimi-inari/game/tools'), 'meshopt_simplifier.js')); await S.ready; const H = JSON.parse(fs.readFileSync(f + '.json')), fd = fs.openSync(f + '.in', 'r'), out = fs.openSync(f + '.out', 'w'), R = [];
  const rd = (n, at, T) => { const b = new ArrayBuffer(n * 4); fs.readSync(fd, new Uint8Array(b), 0, n * 4, at); return new T(b); };
  for (const h of H) { const p = rd(h.nv * 3, h.at, Float32Array), a = rd(h.nv * h.na, h.at + h.nv * 12, Float32Array); let t = rd(h.ni, h.at + h.nv * (12 + 4 * h.na), Uint32Array); const L = []; h.err.forEach((e, i) => { if (e > 0 && t.length) { const cap = h.cap[i] || 0; t = S.simplifyWithAttributes(t, p, 3, a, h.na, h.w, null, 0, e, h.flags)[0]; if (cap && t.length > cap * 3) { let k = e; for (let q = 0; q < 7 && t.length > cap * 3; q++) { k *= 1.5; t = S.simplifyWithAttributes(t, p, 3, a, h.na, h.w, null, 0, k, h.flags)[0]; } } } L.push(t.length); fs.writeSync(out, new Uint8Array(t.buffer, t.byteOffset, t.length * 4)); }); R.push(L); }
  fs.writeFileSync(f + '.res.json', JSON.stringify(R));
})().catch(e => { console.error(e); process.exit(1); });
