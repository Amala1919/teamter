// The lap and the walkable world: positions, heights, walls.
export const START = 15813;      // the start and finish line, metres along the course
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
export class Ground {      // the surface under wheels and feet: road, gutter, shoulder, strip beside it, hillside
  constructor(course, grid) { this.c = course; this.g = grid; }
  road(x, y, hint = -1) { const c = this.c, [s, d] = c.sd(x, y, hint); return this.sec(s, d, x, y); }
  sec(s, d, x, y) { const c = this.c, L = d > 0, a = Math.abs(d), hw = c.at(L ? c.hwL : c.hwR, s), z = c.at(c.z, s); if (a <= hw) return z + .05 * (1 - Math.pow(a / hw, 1.6)); if (a < hw + .4) return z - .05 * (a - hw) / .4; if (a < hw + .62) return z + .06; if (a < hw + 1.55) return z + .02 - (a - hw - .62) * .054; const i = Math.floor(s) % c.n; if (c.tunnel[i] || c.bridge[i]) return z; const w = c.at(L ? c.wallL : c.wallR, s), a0 = w > .3 ? hw + 1.42 + Math.max(w, .6) * .22 : hw + 2.15, z0 = z + (w > .3 ? Math.max(w, .6) : -.3); if (a < a0) return w > .3 ? z - .05 : z - .03 - (a - hw - 1.55) * .45; const g = this.g.at(x, y); if (a > hw + 8) return g; const t = (a - a0) / (hw + 8 - a0); return z0 + (g - z0) * Math.pow(t, .85); }
  at(x, y, z = null, hint = -1) {      // z = where the eye or foot is now: tells tunnel and bridge from the hill above and the valley below
    const c = this.c, [s, d] = c.sd(x, y, hint), i = Math.floor(s) % c.n, a = Math.abs(d), hw = c.at(d > 0 ? c.hwL : c.hwR, s); if (c.tunnel[i]) { if (a < hw + 1.5 && z != null && z < c.at(c.z, s) + 7) return this.sec(s, d, x, y); return this.g.at(x, y); } if (c.bridge[i]) { if (a < hw + 1.2 && (z == null || z > c.at(c.z, s) - 1)) return this.sec(s, d, x, y); return this.g.at(x, y); } if (a < hw + 8) return this.sec(s, d, x, y); return this.g.at(x, y); }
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
