// Loading: files with byte progress, gzip, packed mesh blocks (see codec.py), pictures.
import * as THREE from 'three';

export class Loader {
  constructor(base) { this.base = base; this.got = 0; this.total = 1; this.on = () => {}; }
  async bytes(entry) {      // entry = {file, bytes}; small files travel together (bundle.py): in = number of the parcel, at = place in it
    if (entry.in == null || !this.parcels) return this.whole(entry); const q = this.parcels[entry.in]; if (!q.p) { q.p = this.whole(q).then(open64); q.p.then(() => setTimeout(() => { q.p = null; }, 20000), () => { q.p = null; }); }
    const b = await q.p; return b.slice(entry.at, entry.at + entry.bytes);
  }
  async whole(entry) {      // counts what arrives, tries again three times
    let r, k = 0; const had = this.got; for (;;) { try { r = await fetch(this.base + entry.file); if (!r.ok) throw new Error(entry.file + ' ' + r.status); return await this.body(r, entry); } catch (e) { this.got = had; if (++k > 3) throw e; await new Promise(q => setTimeout(q, 700 * k * k)); } }
  }
  async body(r, entry) {
    if (!r.body) { const b = new Uint8Array(await r.arrayBuffer()); this.got += entry.bytes; this.on(); return b; }
    const rd = r.body.getReader(), parts = [], w = entry.file.endsWith('.json') && entry.bytes ? .75 : 1; let n = 0;      // a parcel is a third longer than what is in it
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; this.got += value.length * w; this.on(); }
    this.got += (entry.bytes || n) - n * w; const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } return out;
  }
  async gz(entry) {
    const b = await this.bytes(entry); if (b[0] !== 31 || b[1] !== 139) return b;      // some servers unpack it already
    return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  }
  async json(entry) { return JSON.parse(new TextDecoder().decode(await this.bytes(entry))); }
  async blob(entry) { return new Blob([await this.bytes(entry)], { type: entry.file.endsWith('.jpg') ? 'image/jpeg' : 'image/webp' }); }
  async bitmap(entry, size) { return decode(await this.blob(entry), size); }
}
async function open64(b) {      // "base64" -> bytes
  const t = new TextDecoder().decode(b.subarray(1, b.length - 1)); if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t); const n = t.length / 4 * 3 - (t.endsWith('==') ? 2 : t.endsWith('=') ? 1 : 0), o = new Uint8Array(n), T = new Uint8Array(128); 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'.split('').forEach((c, i) => { T[c.charCodeAt(0)] = i; });
  for (let i = 0, k = 0; k < n; i += 4) { const v = T[t.charCodeAt(i)] << 18 | T[t.charCodeAt(i + 1)] << 12 | T[t.charCodeAt(i + 2)] << 6 | T[t.charCodeAt(i + 3)]; o[k++] = v >> 16; if (k < n) o[k++] = v >> 8; if (k < n) o[k++] = v; } return o;
}
export async function decode(blob, size, flip = true) {
  const o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none', imageOrientation: flip ? 'flipY' : 'none' }; if (size) { o.resizeWidth = size; o.resizeHeight = size; o.resizeQuality = 'high'; }
  try { return await createImageBitmap(blob, o); } catch (e) { return await createImageBitmap(blob); }
}

const L = new Uint8Array(new Uint16Array([1]).buffer)[0] === 1;
export function block(u8, info, base = 0) {      // one packed block -> typed arrays
  const n = info.nv, m = info.ni; let o = base + info.off;
  const u16 = (out, st, at) => { let v = 0; const lo = o, hi = o + n; for (let i = 0, k = at; i < n; i++, k += st) { v = (v + u8[lo + i] + (u8[hi + i] << 8)) & 65535; out[k] = v; } o += 2 * n; };
  const c8 = (out, st, at) => { let v = 0; for (let i = 0, k = at; i < n; i++, k += st) { v = (v + u8[o + i]) & 255; out[k] = v; } o += n; };
  const pos = new Uint16Array(n * 4), nrm = new Uint8Array(n * 4), uv = new Uint16Array(n * 2), tint = new Uint8Array(n * 4), ex = new Uint8Array(n * 8);
  for (let c = 0; c < 4; c++) u16(pos, 4, c); for (let c = 0; c < 4; c++) c8(nrm, 4, c); for (let c = 0; c < 2; c++) u16(uv, 2, c); for (let c = 0; c < 4; c++) c8(tint, 4, c); for (let c = 0; c < 8; c++) c8(ex, 8, c);
  const idx = n > 65535 ? new Uint32Array(m) : new Uint16Array(m); let nx = 0; for (let i = 0; i < m; i++) { const v = nx - (u8[o + i] + (u8[o + m + i] << 8) + (u8[o + 2 * m + i] << 16)); idx[i] = v; if (v === nx) nx++; }
  return { pos, nrm: new Int8Array(nrm.buffer), uv, tint, ex, idx };
}
export function geometry(b, glassOnly) {
  const g = new THREE.BufferGeometry(); g.setAttribute('aPos', new THREE.BufferAttribute(b.pos, 4)); g.setAttribute('aNrm', new THREE.BufferAttribute(b.nrm, 4, true)); g.setAttribute('aUV', new THREE.BufferAttribute(b.uv, 2)); g.setAttribute('aTint', new THREE.BufferAttribute(b.tint, 4, true));
  const e = new THREE.InterleavedBuffer(b.ex, 8); g.setAttribute('aL0', new THREE.InterleavedBufferAttribute(e, 4, 0, true)); g.setAttribute('aL1', new THREE.InterleavedBufferAttribute(e, 4, 4, true)); g.setIndex(new THREE.BufferAttribute(b.idx, 1)); return g;
}
const one = () => 1;
export function matrix(info, m = new THREE.Matrix4()) {      // unpacks positions; the last row carries the uv range
  const s = info.step, b = info.base, e = m.elements; e.fill(0); e[0] = s[0]; e[5] = s[1]; e[10] = s[2]; e[12] = b[0]; e[13] = b[1]; e[14] = b[2]; e[15] = 1; e[3] = info.uv[0]; e[7] = info.uv[1]; e[11] = info.uv[2]; m.determinant = one; return m;      // three must not read a mirror image from the last row
}
export function free(g) {      // the graphics card has its own copy: let the arrays go
  for (const k in g.attributes) { const a = g.attributes[k]; (a.isInterleavedBufferAttribute ? a.data : a).onUpload(function () { this.array = new this.array.constructor(0); }); } g.index.onUpload(function () { this.array = new this.array.constructor(0); });
}
export function dataTex(arr, w, h, fmt, type, internal, linear) { const t = new THREE.DataTexture(arr, w, h, fmt, type); t.internalFormat = internal; t.minFilter = t.magFilter = linear ? THREE.LinearFilter : THREE.NearestFilter; t.generateMipmaps = false; t.unpackAlignment = 1; t.needsUpdate = true; return t; }
