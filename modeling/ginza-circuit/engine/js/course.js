// The lap and the walkable world: positions, heights, walls.
export class Course {
  constructor(j) { Object.assign(this, j); this.n = j.N; const n = this.n; this.tx = new Float32Array(n); this.ty = new Float32Array(n); for (let i = 0; i < n; i++) { const a = (i + 1) % n, b = (i + n - 1) % n, x = this.x[a] - this.x[b], y = this.y[a] - this.y[b], l = Math.hypot(x, y); this.tx[i] = x / l; this.ty[i] = y / l; }
    this.cell = 24; this.grid = new Map(); for (let i = 0; i < n; i += 2) { const k = this.key(this.x[i], this.y[i]); if (!this.grid.has(k)) this.grid.set(k, []); this.grid.get(k).push(i); } }
  key(x, y) { return Math.floor(x / this.cell) * 4096 + Math.floor(y / this.cell); }
  at(a, s) { const n = this.n; s = ((s % n) + n) % n; const i = Math.floor(s), f = s - i; return a[i % n] * (1 - f) + a[(i + 1) % n] * f; }
  yaw(s) { return Math.atan2(this.at(this.ty, s), this.at(this.tx, s)); }
  pos(s, d = 0) { const tx = this.at(this.tx, s), ty = this.at(this.ty, s), l = Math.hypot(tx, ty); return [this.at(this.x, s) - ty / l * d, this.at(this.y, s) + tx / l * d, this.at(this.z, s)]; }
  sd(x, y, hint = -1) {      // nearest distance along the lap and offset to the left; hint keeps to the same street
    let best = 1e18, bi = 0; const n = this.n, tr = i => { i = ((i % n) + n) % n; const q = (this.x[i] - x) ** 2 + (this.y[i] - y) ** 2; if (q < best) { best = q; bi = i; } };
    if (hint >= 0) { const h = Math.round(hint); for (let k = -14; k <= 14; k++) tr(h + k); if (best > 900) hint = -1; }
    if (hint < 0) { const c = this.cell, X = Math.floor(x / c), Y = Math.floor(y / c); for (let r = 0; r < 14; r++) { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (Math.max(Math.abs(a), Math.abs(b)) === r) { const l = this.grid.get((X + a) * 4096 + Y + b); if (l) l.forEach(tr); } if (best < (r * c) ** 2) break; } const b0 = bi; tr(b0 - 1); tr(b0 + 1); }
    const rx = x - this.x[bi], ry = y - this.y[bi], t = rx * this.tx[bi] + ry * this.ty[bi]; return [((bi + t) % n + n) % n, rx * -this.ty[bi] + ry * this.tx[bi]];
  }
}
export class Ground {      // street heights on a 1 m grid
  constructor(e, u8) { Object.assign(this, { x0: e.x0, y0: e.y0, st: e.step, w: e.w, h: e.h }); const n = e.w * e.h; this.z = new Uint16Array(n); for (let j = 0; j < e.h; j++) { let v = 0; for (let i = 0; i < e.w; i++) { const k = j * e.w + i; v = (v + u8[k] + (u8[n + k] << 8)) & 65535; this.z[k] = v; } } }
  at(x, y) { const u = Math.min(Math.max((x - this.x0) / this.st, 0), this.w - 1.01), v = Math.min(Math.max((y - this.y0) / this.st, 0), this.h - 1.01), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * this.w + i, z = this.z; return ((z[k] * (1 - a) + z[k + 1] * a) * (1 - b) + (z[k + this.w] * (1 - a) + z[k + this.w + 1] * a) * b) / 1000; }
}
export class Walls {      // house fronts (segments) and things that stand about (turned boxes)
  constructor(seg, box) { this.seg = seg; this.box = box; this.c = 8; this.g = new Map(); const put = (x, y, v) => { const k = Math.floor(x / 8) * 4096 + Math.floor(y / 8); if (!this.g.has(k)) this.g.set(k, new Set()); this.g.get(k).add(v); };
    for (let i = 0; i < seg.length; i += 6) { const n = Math.ceil(Math.hypot(seg[i + 2] - seg[i], seg[i + 3] - seg[i + 1]) / 2) + 1; for (let k = 0; k <= n; k++) put(seg[i] + (seg[i + 2] - seg[i]) * k / n, seg[i + 1] + (seg[i + 3] - seg[i + 1]) * k / n, i); }
    for (let i = 0; i < box.length; i += 6) { const r = Math.hypot(box[i + 3], box[i + 4]), n = Math.ceil(r / 4); for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) put(box[i] + a / Math.max(n, 1) * r, box[i + 1] + b / Math.max(n, 1) * r, -1 - i); } }
  near(x, y, f) { const X = Math.floor(x / 8), Y = Math.floor(y / 8), s = new Set(); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const l = this.g.get((X + a) * 4096 + Y + b); if (l) for (const v of l) if (!s.has(v)) { s.add(v); f(v); } } }
  push(p, r, z = 1e9, skip = null) {      // move a round body of radius r out of walls and things; p = [x, y]
    let hit = 0; const q = this; this.near(p[0], p[1], v => {
      if (v >= 0) { const s = q.seg, ax = s[v], ay = s[v + 1], bx = s[v + 2] - ax, by = s[v + 3] - ay, l2 = bx * bx + by * by || 1, t = Math.min(1, Math.max(0, ((p[0] - ax) * bx + (p[1] - ay) * by) / l2)), dx = p[0] - ax - bx * t, dy = p[1] - ay - by * t, l = Math.sqrt(l2), side = (dx * by - dy * bx) / l, d = Math.hypot(dx, dy); if (d < r + (side < 0 ? 1.2 : 0) && t > 0 && t < 1) { const nx = by / l, ny = -bx / l, m = r - side; if (m > 0 && m < 1.6) { p[0] += nx * m; p[1] += ny * m; hit = 1; } } else if (d < r && d > 1e-6) { p[0] += dx / d * (r - d); p[1] += dy / d * (r - d); hit = 1; } }
      else { const i = -1 - v, b = q.box; if (b[i + 5] < z || (skip && skip(i))) return; const c = Math.cos(b[i + 2]), s = Math.sin(b[i + 2]), dx = p[0] - b[i], dy = p[1] - b[i + 1], u = dx * c + dy * s, w = -dx * s + dy * c, hx = b[i + 3], hy = b[i + 4], cx = Math.min(hx, Math.max(-hx, u)), cy = Math.min(hy, Math.max(-hy, w)); let ex = u - cx, ey = w - cy, d = Math.hypot(ex, ey), mu = 0, mw = 0; if (d > 1e-6) { if (d >= r) return; mu = ex / d * (r - d); mw = ey / d * (r - d); } else { const a = hx + r - Math.abs(u), e = hy + r - Math.abs(w); if (a < 0 || e < 0) return; if (a < e) mu = Math.sign(u || 1) * a; else mw = Math.sign(w || 1) * e; } p[0] += mu * c - mw * s; p[1] += mu * s + mw * c; hit = 1; } });
    return hit;
  }
}
