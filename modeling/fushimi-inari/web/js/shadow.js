// Pictures of what stands between the sun and the ground near the eye, side by side in one depth texture. The sun stands still: a picture is made again only when the visitor has moved on.
import * as THREE from 'three';
const V3 = THREE.Vector3;
export class Shadows {
  constructor(r, world) { this.r = r; this.w = world; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.cam.matrixAutoUpdate = false; this.cam.matrixWorldAutoUpdate = false; this.cam.updateMatrixWorld = () => {}; this.last = []; this.make(); }
  make() { const q = this.w.q, n = q.cas.length, s = q.shadow; if (this.rt) { this.rt.depthTexture.dispose(); this.rt.dispose(); } const t = this.rt = new THREE.WebGLRenderTarget(s * n, s, { generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), d = t.depthTexture = new THREE.DepthTexture(s * n, s, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; this.r.initRenderTarget(t); this.w.U.uSM.value = d; this.w.U.uSMi.value.set(1 / (s * n), 1 / s, s, 0); this.last = []; }
  render(eye, dir, all) {
    const q = this.w.q, U = this.w.U, r = this.r, s = q.shadow, n = q.cas.length, D = U.uSunD.value; let tri = 0, calls = 0, made = 0; const R = new V3(-D.y, D.x, 0).normalize(), A = { r: R, u: new V3().crossVectors(D, R), d: D.clone() }, l = Math.hypot(dir.x, dir.y) || 1, f = new V3(dir.x / l, dir.y / l, 0), sk = D.x.toFixed(4) + D.z.toFixed(4);
    q.cas.forEach((h, c) => {
      const C = eye.clone().addScaledVector(f, h * .62 * Math.min(1, l + .2)); C.z -= 1; const tx = 2 * h / s, cu = Math.round(C.dot(A.r) / tx) * tx, cv = Math.round(C.dot(A.u) / tx) * tx, L = this.last[c]; if (!all && L && L[2] === sk && (Math.hypot(L[0] - cu, L[1] - cv) < h * (c === 0 ? .10 : .13) || (made && Math.hypot(L[0] - cu, L[1] - cv) < h * .3))) return; made++;      // one picture at a time as long as that is good enough
      const far = [70, 110, 190][c] ?? 190, back = h * 1.5 + 25, w0 = C.dot(A.d), P = new V3().addScaledVector(A.r, cu).addScaledVector(A.u, cv).addScaledVector(A.d, w0 + far), k = this.cam; k.left = -h; k.right = h; k.top = h; k.bottom = -h; k.near = 0; k.far = far + back; k.updateProjectionMatrix(); k.projectionMatrixInverse.copy(k.projectionMatrix).invert(); k.matrixWorld.makeBasis(A.r, A.u, A.d).setPosition(P); k.position.copy(P); k.matrixWorldInverse.copy(k.matrixWorld).invert(); this.last[c] = [cu, cv, sk];
      const [a, b] = this.w.cull(eye, null, 1, { h, cu, cv, w: w0, r: A.r, u: A.u, far, back, c }); tri += a; calls += b; this.w.ranges(true); const t = this.rt; t.viewport.set(c * s, 0, s, s); t.scissor.set(c * s, 0, s, s); t.scissorTest = true; r.setRenderTarget(t); r.clear(); r.render(this.w.shade, k);
      U.uSMat.value[c].set(.5 / n, 0, 0, (.5 + c) / n, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse);
    }); this.w.stats.shadow = { tri: Math.round(tri), calls, made };
  }
}
