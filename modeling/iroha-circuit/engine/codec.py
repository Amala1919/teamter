"""Packed mesh blocks for the web page. One block = one draw (positions, normals, uv, tint, extra, indices).
Streams, one after the other, every 16-bit channel as low bytes then high bytes, every channel stored as differences along the vertex order:
  pos x y z (u16), layer (u16), normal x y z + seed (u8, normal = signed byte/127), uv u v (u16), tint r g b + glow (u8), extra 8 x u8, index (code = next new vertex - index, u24 in three byte planes)
World position = base + u16*step. uv = uvbase + u16*uvstep. tint = (u8/255)^2*2. glow = (u8/255)^2*64. RGBM light = rgb*m*16."""
import numpy as np
SIZES = (2.0, .7, .25, 0.)            # parts are sorted by size, so that far blocks can stop early
def rgbm(c, rng=16.):
    """linear rgb -> 4 bytes"""
    c = np.maximum(np.asarray(c, float), 0); q = np.maximum(c.max(-1, keepdims=True), 1e-9); c = c*((1-np.exp(-q/rng))*rng/q)/rng;      # bright lamps keep their hue
    m = np.ceil(np.clip(c.max(-1, keepdims=True), 1/255, 1)*255)/255; return np.concatenate([np.round(np.clip(c/m, 0, 1)*255), m*255], -1).astype(np.uint8)
def tint8(t): return np.round(np.sqrt(np.clip(t, 0, 2)/2)*255).astype(np.uint8)
def glow8(g): return np.round(np.sqrt(np.clip(g, 0, 64)/64)*255).astype(np.uint8)
def snap(lo, hi, fine=1/512, finez=1/1024):
    """origin and step on a common grid, so that neighbouring blocks meet without cracks"""
    st = []
    for a, b, f in zip(lo, hi, (fine, fine, finez)):
        while (b-a)/f > 65000: f *= 2
        st.append(f)
    st = np.array(st); return np.floor(np.asarray(lo)/st)*st, st
def d16(v): v = np.asarray(v, np.uint16); d = np.diff(v, prepend=v[:1]*0).astype(np.uint16); return (d & 255).astype(np.uint8).tobytes()+(d >> 8).astype(np.uint8).tobytes()
def d8(v): v = np.asarray(v, np.uint8); return np.diff(v, prepend=v[:1]*0).astype(np.uint8).tobytes()
def partsize(q, tri):
    """diagonal of the connected piece every triangle belongs to (pieces join where points coincide)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, inv = np.unique(np.ascontiguousarray(q).view([('', q.dtype)]*q.shape[1]).ravel(), return_inverse=True); t = inv[tri]; n = inv.max()+1; e = np.concatenate([t[:, :2], t[:, 1:]]); _, lab = connected_components(coo_matrix((np.ones(len(e), bool), (e[:, 0], e[:, 1])), (n, n)), False)
    L = lab[t[:, 0]]; k = L.max()+1; lo = np.full((k, 3), 1e9); hi = np.full((k, 3), -1e9); p = q.astype(float); a = np.repeat(L, 3); np.minimum.at(lo, a, p[tri.ravel()]); np.maximum.at(hi, a, p[tri.ravel()]); return lo, hi, L
def encode(pos, nrm, uv, tint, glow, layer, extra, seed, tri, sort=True, fine=1/512):
    """arrays per vertex -> (bytes, info). extra: (n,8) u8, seed: (n,) u8"""
    lo, hi = pos.min(0), pos.max(0); base, step = snap(lo, hi, fine, min(fine, 1/1024)); q = np.round((pos-base)/step).astype(np.uint16)
    uv = np.asarray(uv, float); ub = uv.min(0); us = max(float((uv.max(0)-ub).max())/65535, 1e-9); w = np.round((uv-ub)/us).astype(np.uint16)
    n = np.round(np.clip(nrm, -1, 1)*127).astype(np.int8).view(np.uint8)
    R = np.concatenate([q.view(np.uint8).reshape(len(q), -1), np.asarray(layer, np.uint16).reshape(-1, 1).view(np.uint8).reshape(len(q), -1), n, np.asarray(seed, np.uint8).reshape(-1, 1), w.view(np.uint8).reshape(len(q), -1), tint8(tint), glow8(np.asarray(glow).reshape(-1, 1)), extra], 1); R = np.ascontiguousarray(R)
    u, inv = np.unique(R.view(np.dtype((np.void, R.shape[1]))).ravel(), return_inverse=True); U = u.view(np.uint8).reshape(len(u), R.shape[1]); t = inv.reshape(-1)[tri]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    if not len(t): return None, None
    if sort:
        Q = U[:, :6].copy().view(np.uint16).reshape(-1, 3); a, b, L = partsize(Q, t); size = np.linalg.norm((b-a)*step, axis=1)[L]; cls = np.searchsorted(-np.array(SIZES), -size, 'left'); cls = np.minimum(cls, len(SIZES)-1); o = np.lexsort((L, cls)); t = t[o]; cum = [int((cls <= k).sum())*3 for k in range(len(SIZES))]
    else: cum = [len(t)*3]*len(SIZES)
    f = t.ravel(); _, first, back = np.unique(f, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(order), int); rank[order] = np.arange(len(order)); idx = rank[back.reshape(-1)]; keep = f[np.sort(first)]; U = U[keep]
    nxt = np.concatenate([[0], np.maximum.accumulate(idx)[:-1]+1]); code = (nxt-idx).astype(np.uint32)
    u16 = lambda c: U[:, c:c+2].copy().view(np.uint16).ravel()
    out = b''.join([d16(u16(0)), d16(u16(2)), d16(u16(4)), d16(u16(6)), *[d8(U[:, k]) for k in range(8, 12)], d16(u16(12)), d16(u16(14)), *[d8(U[:, k]) for k in range(16, 28)], (code & 255).astype(np.uint8).tobytes(), ((code >> 8) & 255).astype(np.uint8).tobytes(), ((code >> 16) & 255).astype(np.uint8).tobytes()])
    r = lambda a, k=5: [round(float(x), k) for x in a]
    return out, dict(nv=len(U), ni=len(idx), lod=cum, base=[float(x) for x in base], step=[float(x) for x in step], uv=[float(ub[0]), float(ub[1]), us], box=r([*lo, *hi], 3))
