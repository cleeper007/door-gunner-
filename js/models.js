// Aircraft, the door gun, and everything in the camps. Shapes and textures come from tools/bl.
{
  const { lerp, noise, clamp } = G, PI = Math.PI;
  const mats = {};
  const lam = () => mats.lam || (mats.lam = G.mat(new THREE.MeshLambertMaterial({ vertexColors: true })));
  const mesh = (B, m, sh = true) => { const o = new THREE.Mesh(B.build ? B.build() : B, m); o.castShadow = sh; o.receiveShadow = true; return o; };
  G.models = {}; G.bladeMats = new Set();

  // ---------- the Huey from outside ----------
  const hull = k => mats['h_' + k] || (mats['h_' + k] = G.mat(new THREE.MeshStandardMaterial({ map: G.tex[k + '_c'], aoMap: G.tex[k + '_r'], roughnessMap: G.tex[k + '_r'], metalnessMap: G.tex[k + '_r'], roughness: 1, metalness: 1, envMapIntensity: 1.1 })));
  G.models.huey = () => { const g = new THREE.Group(); g.add(mesh(G.sculpt.huey, hull('huey')));
    const rotor = new THREE.Group(), blades = G.models.blades(7.3, .22, .9), hub = mesh(G.sculpt.hub, hull('hub')); blades.position.y = .03; rotor.add(blades, hub); rotor.position.set(-.35, 2.38, 0); g.add(rotor);
    const tail = G.models.blades(1.3, .7, .5); tail.children[0].rotation.x = tail.children[1].rotation.x = PI / 2; tail.position.set(-8.18, 2.30, -.34); g.add(tail);
    g.userData.spin = t => { rotor.rotation.y = t * 21; tail.rotation.z = t * 60; }; return g; };
  const discT = () => mats.discT || (mats.discT = G.canvas(256, 256, (c, w) => { const g = c.createRadialGradient(128, 128, 8, 128, 128, 127); g.addColorStop(0, 'rgba(20,20,16,.5)'); g.addColorStop(.2, 'rgba(24,24,20,.22)'); g.addColorStop(.9, 'rgba(30,30,24,.17)'); g.addColorStop(.93, 'rgba(60,54,36,.13)'); g.addColorStop(.99, 'rgba(60,54,36,.06)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, w, w); }));
  G.models.blades = (r, sweep, op) => { const g = new THREE.Group(), P = [], C = [], I = [], NR = 10, NA = 14, c = G.hdr ? 1 : 1; for (const s of [0, PI]) { const o = P.length / 3; for (let i = 0; i <= NR; i++) for (let j = 0; j <= NA; j++) { const q = i / NR * r + .25, a = s + (j / NA - .5) * (sweep + .5 / q), e = Math.min(1, Math.min(j, NA - j) / NA * 3.2), w = Math.min(1, .55 / (q * sweep + .3)); P.push(Math.cos(a) * q, 0, Math.sin(a) * q); const tip = q > r * .955; C.push(...(tip ? r < 2 ? [.13, .11, .05] : [.42, .30, .07] : [.028, .03, .024]), e * e * (3 - 2 * e) * Math.min(1, w * 1.9)); } for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = o + i * (NA + 1) + j; I.push(a, a + 1, a + NA + 1, a + 1, a + NA + 2, a + NA + 1); } }
    const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); b.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); b.setIndex(I); const m = new THREE.Mesh(b, G.mat(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide }))); m.renderOrder = 6; const dd = G.models.disc(r); G.bladeMats.add(m.material); G.bladeMats.add(dd.material); g.add(m, dd); return g; };
  G.models.disc = r => { const d = new THREE.Mesh(new THREE.CircleGeometry(r, 48).rotateX(-PI / 2), G.mat(new THREE.MeshBasicMaterial({ map: discT(), transparent: true, depthWrite: false, side: THREE.DoubleSide }))); d.renderOrder = 5; return d; };

  // ---------- door frame seen from the gunner's seat (camera near origin, looking out along -Z, nose toward +X) ----------
  // baked parts (tools/bl): colour, AO/roughness/metal and normals come from the bake. Sunlight only gets in through the open door
  const doorLit = s => { s.uniforms.uRigInv = G.U.uRigInv; s.uniforms.uSunR = G.U.uSunR; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uRigInv;varying vec3 vRig;').replace('#include <project_vertex>', `#include <project_vertex>
    {vec4 rp=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    rp=instanceMatrix*rp;
    #endif
    vRig=(uRigInv*modelMatrix*rp).xyz;}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
    varying vec3 vRig;uniform vec3 uSunR;
    float boxIn(vec2 p,vec2 a,vec2 b,float r){vec2 q=smoothstep(a-r,a+r,p)*(1.-smoothstep(b-r,b+r,p));return q.x*q.y;}
    float doorSun(vec3 p){float t=(-.93-p.z)/uSunR.z;vec3 q=p+uSunR*t;float r=.006+.012*abs(t);if(p.z>-.93)return uSunR.z<-.01?boxIn(q.xy,vec2(-1.22,-1.18),vec2(1.16,.65),r):0.;return uSunR.z<=0.?1.:1.-boxIn(q.xy,vec2(-4.,-1.35),vec2(4.,.95),r);}`)
      .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );directLight.color*=doorSun(vRig);'))
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif(!(dot(normal,normal)>.25))normal=normalize(vNormal);if(dot(normal,normalize(vViewPosition))<-.2)normal=-normal;')
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(5.));if(!(reflectedLight.directSpecular.r>=0.))reflectedLight.directSpecular=vec3(0.);if(!(reflectedLight.indirectSpecular.r>=0.))reflectedLight.indirectSpecular=vec3(0.);
{float o=mix(.34,1.,smoothstep(.35,-1.05,vRig.z));reflectedLight.indirectDiffuse*=o;reflectedLight.indirectSpecular*=o;
#ifdef USE_AOMAP
reflectedLight.indirectSpecular*=mix(.5,1.,ambientOcclusion);reflectedLight.directDiffuse*=mix(.55,1.,ambientOcclusion);
#endif
}`)
      .replace('#include <opaque_fragment>', 'if(!(dot(outgoingLight,vec3(1.))<60.))outgoingLight=diffuseColor.rgb*.25;outgoingLight=clamp(outgoingLight,0.,6.);\n#include <opaque_fragment>'); };
  doorLit.key = 'door';
  const baked = (k, o = {}) => mats['b_' + k] || (() => { const c = G.tex[k + '_c'], r = G.tex[k + '_r'], n = o.n ? G.tex[k + '_n'] : null; for (const t of [c, r, n]) if (t) t.channel = 0; r.wrapS = r.wrapT = c.wrapS = c.wrapT = THREE.ClampToEdgeWrapping; return mats['b_' + k] = G.mat(new THREE.MeshStandardMaterial({ map: c, aoMap: r, roughnessMap: r, metalnessMap: r, roughness: 1, metalness: 1, normalMap: n, color: k === 'arms' ? new THREE.Color(1.0, .86, .62) : new THREE.Color(1, 1, 1), normalScale: new THREE.Vector2(o.n || 1, o.n || 1), envMapIntensity: o.env || 1, side: k === 'arms' ? THREE.DoubleSide : THREE.FrontSide }), doorLit); })();
  const part = (k, o) => { const m = new THREE.Mesh(G.sculpt[k], baked(k, o)); m.frustumCulled = false; return m; };
  G.models.cabin = () => { const g = new THREE.Group(); g.add(part('cabin'));
    const rotor = G.models.blades(7.2, .36, .42);  rotor.position.set(-.3, 1.75, 1.2); g.add(rotor); g.userData.rotor = rotor; return g; };

  // ---------- the door gun on its mount (origin at the pintle pivot, barrel along -Z) ----------
  G.models.m60 = () => { const g = new THREE.Group(); g.add(part('gun'), part('arms', { n: .8, env: .8 }));
    const lab = G.canvas(256, 128, c => { c.fillStyle = '#c9ab3a'; c.font = '700 34px "Saira Stencil One",sans-serif'; c.fillText('220 CARTRIDGES', 8, 40); c.fillText('7.62 MM LINKED', 8, 80); c.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 420; i++) { c.globalAlpha = Math.random() * .7; c.beginPath(); c.arc(Math.random() * 256, Math.random() * 128, Math.random() * 2.6, 0, 7); c.fill(); } }), lm = new THREE.Mesh(new THREE.PlaneGeometry(.082, .041), G.mat(new THREE.MeshStandardMaterial({ map: lab, transparent: true, roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2 }), doorLit)); lm.position.set(-.222, -.151, .1262); g.add(lm);
    const hot = new THREE.Mesh(new THREE.CylinderGeometry(.0186, .0186, .40, 20, 1, true).rotateX(PI / 2), new THREE.MeshBasicMaterial({ color: 0xff3a08, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); hot.position.set(0, .066, -.45); g.add(hot);
    const N = 26, belt = new THREE.InstancedMesh(G.sculpt.round, baked('round', { env: 1.25 }), N); belt.frustumCulled = false; g.add(belt);
    const curve = new THREE.CatmullRomCurve3([[-.012, .0815], [-.040, .0828], [-.072, .0905], [-.112, .1050], [-.150, .0890], [-.176, .0500], [-.190, -.0050], [-.200, -.0620], [-.212, -.1000]].map(p => new THREE.Vector3(p[0], p[1], -.022))), len = curve.getLength(), mt = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), zz = new THREE.Vector3(0, 0, 1), yy = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    g.userData.belt = (phase, wob) => { for (let i = 0; i < N; i++) { const t = clamp((i + 1 - phase % 1) * .0146 / len), p = curve.getPointAt(t), tn = curve.getTangentAt(t), id = Math.floor(phase) + i; const w = Math.sin(t * PI) * wob; p.y += w * Math.sin(i * 1.3 + phase * 6) * .007; p.z += Math.sin(id * 2.7) * .0012 + w * .006 * Math.sin(i * .8 + phase * 4); q.setFromAxisAngle(zz, Math.atan2(-tn.y, -tn.x)); q2.setFromAxisAngle(yy, Math.sin(id * 1.9) * .025); q.multiply(q2); mt.compose(p, q, one); belt.setMatrixAt(i, mt); } belt.instanceMatrix.needsUpdate = true; };
    g.userData.belt(0, 0); g.userData.hot = hot; g.userData.muzzle = new THREE.Vector3(0, .066, -.83); g.userData.eject = new THREE.Vector3(.045, .045, -.02); return g; };

  // ---------- targets and scenery that breaks ----------
  const pmat = G.propMat = () => mats.prop || (mats.prop = G.mat(new THREE.MeshLambertMaterial({ map: G.tex.props_c, side: THREE.DoubleSide })));
  const prop = (k, sc, gr = new THREE.Group()) => { gr.add(mesh(G.sculpt['p_' + k], pmat())); gr.scale.setScalar(sc); return gr; };
  G.models.tower = () => prop('tower', 1.2); G.models.drums = () => prop('drums', 1.4); G.models.crates = () => prop('crates', 1.36); G.models.sampan = () => prop('boat', 1.36);
  G.models.aa = () => { const g = prop('pit', 1.42); g.add(mesh(G.sculpt.p_mount, pmat())); const gun = new THREE.Group(); gun.add(mesh(G.sculpt.p_dshk, pmat())); gun.position.y = 1.22; g.add(gun); g.userData.gun = gun; return g; };
  G.models.phantom = () => { const g = new THREE.Group(); g.add(mesh(G.sculpt.phantom, hull('phantom'))); for (const s of [-1, 1]) for (const [l, r, o] of [[4.2, .36, .35], [2.4, .24, .8]]) { const f = new THREE.Mesh(new THREE.ConeGeometry(r, l, 14, 1, true).rotateZ(PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 2.1, .7), transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); f.position.set(-6.6 - l / 2, -.14, s * 1.05); g.add(f); } g.scale.setScalar(1.15); return g; };
  G.models.canister = () => { const B = new G.Builder(); B.cap(.4, 2.2, { rot: [0, 0, PI / 2], color: '#c9ccc0' }, 4, 9); B.box(.5, .9, .05, { at: [-1.4, 0, 0], color: '#9ea192' }); return mesh(B, lam(), false); };
  G.models.rocket = () => { // PG-7: fuze, ogive, back cone, thin motor tube, tail fins
    const B = new G.Builder(), o = '#4d5330', L = (pts, c) => B.add(new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(q[0], q[1])), 14), { rot: [PI / 2, 0, 0], color: c }); L([[0, .62], [.012, .61], [.014, .55], [.022, .54]], '#8d8f8c'); L([[.022, .54], [.040, .44], [.0425, .36], [.040, .30], [.022, .14], [.020, .10]], o); L([[.020, .10], [.020, -.28], [.014, -.30], [.014, -.52], [0, -.52]], '#33362a'); for (let i = 0; i < 4; i++) { const a = i * PI / 2; B.box(i % 2 ? .10 : .003, i % 2 ? .003 : .10, .07, { at: [Math.cos(a) * .05, Math.sin(a) * .05, -.47], color: '#2b2d26' }); } const g = mesh(B, lam(), false); g.scale.setScalar(1.6); return g; };
}
