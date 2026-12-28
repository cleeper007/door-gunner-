// The enemy: one skinned figure (tools/bl/soldier.py) posed every frame. Hands and feet are placed by IK, so rifles stay in both hands.
{
  const { lerp, clamp, noise, smooth } = G, V3 = THREE.Vector3, PI = Math.PI, C = h => new THREE.Color(h);
  const HIPS = 0, SPINE = 1, CHEST = 2, HEAD = 3, ARM = [4, 7], LEG = [10, 13];
  // washed-out cloth, so a man still shows as a man from the air. Each job has its own colours and outline:
  // riflemen in dark pyjamas and straw hats, rocket men in green with a pack of spare rockets, lookouts and gun crews in khaki and sun helmets, boatmen in brown with bare arms
  // shirt, trousers, skin, hair, webbing, pouches, rice roll, sandals. hc: helmet cloth, arm: sleeves rolled up past here, scarf, pack
  const LOOKS = [
    { c: ['#565d6b', '#474c56', '#b98558', '#1a1613', '#7d7048', '#867b50', '#b5ab86', '#2a2622'], hat: 'cone', scarf: '#c9bfa4' },
    { c: ['#4d5159', '#43464d', '#ad7b50', '#1a1613', '#7d7048', '#7f774c', '#a89e78', '#2a2622'], hat: 'boonie', hc: '#777a55' },
    { c: ['#4b6078', '#4a4d55', '#b57f53', '#17130f', '#7a6d46', '#7f774c', '#a5543f', '#2a2622'], hat: null, scarf: '#c4b8a0', arm: .40 },
    { c: ['#6c7c45', '#5f6d3c', '#b17d52', '#1a1613', '#857a50', '#8c8255', '#6c7c45', '#2b281f'], hat: 'sun', hc: '#7f8a52', pack: 1 },
    { c: ['#b09a68', '#a08b5c', '#b17d52', '#1a1613', '#6f5f3a', '#7a6a42', '#b09a68', '#2b281f'], hat: 'sun', hc: '#b8a573' },
    { c: ['#b09a68', '#8f7c50', '#b17d52', '#1a1613', '#6f5f3a', '#7a6a42', '#b09a68', '#2b281f'], hat: 'sun', hc: '#a89663', arm: .34 },
    { c: ['#96704a', '#57534e', '#bb8759', '#1a1613', '#96704a', '#8a6643', '#c2b48c', '#2a2622'], hat: 'cone', arm: .30 }
  ], ROLE = { vc: [0, 0, 1, 2], rpg: [3], tower: [4], aa: [5], crew: [6] };
  const lathe = (pr, seg) => new THREE.LatheGeometry(pr.map(v => new THREE.Vector2(...v)), seg);
  const hatGeo = (k, B, hc) => { const y = 1.60, z = -.004;
    if (k === 'cone') { const pr = [[.004, .200], [.05, .178], [.16, .104], [.255, .036], [.300, .004], [.303, -.006]]; B.add(lathe(pr.slice().reverse(), 26), { at: [0, y, z], rot: [-.10, 0, 0], color: '#a08a55', shade: p => .70 + .34 * noise(Math.hypot(p.x, p.z) * 95, 3) + .24 * noise(p.x * 30, p.z * 30) }); B.add(lathe(pr.map(v => [v[0] * .985, v[1] - .012]), 26), { at: [0, y, z], rot: [-.10, 0, 0], color: '#57482a' }); B.tube([[-.085, y + .03, .01], [-.062, 1.49, .05], [0, 1.448, .066], [.062, 1.49, .05], [.085, y + .03, .01]], .005, { color: '#8b8468' }, 12, 4); }
    else if (k === 'sun') { B.add(lathe([[.004, -.004], [.130, -.030], [.212, -.026], [.216, -.018], [.206, -.010], [.140, .020], [.130, .062], [.108, .108], [.066, .136], [.004, .146]], 24), { at: [0, y + .02, z], rot: [-.04, 0, 0], scale: [.98, 1.04, 1.15], color: hc, shade: p => .8 + .35 * noise(p.x * 40, p.z * 40) }); }
    else if (k === 'boonie') { B.add(lathe([[.004, -.010], [.110, -.018], [.188, -.046], [.192, -.040], [.120, .004], [.104, .014], [.098, .066], [.082, .086], [.004, .094]], 22), { at: [0, y + .02, z], rot: [-.06, 0, 0], scale: [.98, 1.04, 1.08], color: hc, shade: p => .78 + .4 * noise(p.x * 34, p.z * 34) }); } };
  // a rocket: warhead, neck and boom, nose along +y from the origin
  const pg7 = (B, o, col) => B.add(lathe([[.004, .245], [.012, .235], [.041, .115], [.0425, .095], [.0425, .055], [.022, .0], [.016, -.09]].reverse(), 12), { color: col, ...o });
  const kitGeo = (L, B) => { if (L.scarf) B.tube([[.070, 1.462, -.052], [.092, 1.440, .012], [.052, 1.418, .082], [-.020, 1.405, .100], [-.080, 1.432, .058], [-.086, 1.462, -.030], [0, 1.470, -.084], [.070, 1.462, -.052]], .023, { color: L.scarf, shade: p => .72 + .4 * ((Math.floor(p.x * 60) + Math.floor(p.y * 60) + Math.floor(p.z * 60)) & 1) }, 22, 6);
    if (L.pack) { const cv = '#a3966a'; B.rbox(.31, .36, .15, .045, { at: [0, 1.17, -.255], color: cv, shade: p => .80 + .35 * noise(p.x * 24 + 5, p.y * 17) }); B.rbox(.33, .10, .17, .035, { at: [0, 1.335, -.255], color: '#b3a678' }); for (const q of [-1, 1]) B.rbox(.024, .27, .012, .004, { at: [q * .085, 1.20, -.335], color: '#5d5233' }); [[-.105, 1.47, .16], [.005, 1.43, 0], [.112, 1.49, -.16]].forEach(([x, y, r]) => { pg7(B, { at: [x, y, -.275], rot: [-.10, 0, r], scale: [1.35, 1.25, 1.35] }, '#8d9654'); B.cyl(.020, .020, .16, 8, { at: [x + r * .12, y - .13, -.262], color: '#b9a878' }); }); } };
  // rifles: origin at the pistol grip, barrel along +z
  const steel = '#34363a', wood = '#6e4526';
  const GUNS = {
    ak: () => { const B = new G.Builder(); B.rbox(.030, .062, .260, .008, { at: [0, .042, .095], color: steel }); B.rbox(.024, .014, .240, .006, { at: [0, .078, .090], color: '#2b2c30' }); B.rbox(.034, .042, .170, .012, { at: [0, .046, .300], color: wood }); B.rbox(.028, .020, .150, .008, { at: [0, .078, .300], color: wood }); B.cyl(.0085, .0085, .310, 8, { at: [0, .050, .500], rot: [PI / 2, 0, 0], color: steel }); B.cyl(.0065, .0065, .18, 6, { at: [0, .078, .43], rot: [PI / 2, 0, 0], color: steel }); B.box(.006, .050, .012, { at: [0, .080, .600], color: steel }); B.cyl(.011, .011, .030, 8, { at: [0, .050, .655], rot: [PI / 2, 0, 0], color: steel });
      B.rbox(.026, .085, .036, .010, { at: [0, -.022, -.012], rot: [.32, 0, 0], color: wood }); for (let i = 0; i < 5; i++) { const a = i * .17; B.box(.022, .046, .050, { at: [0, -.006 - i * .034, .128 + i * i * .0062], rot: [-a, 0, 0], color: '#2a2b2e' }); } B.rbox(.028, .050, .220, .010, { at: [0, .026, -.140], rot: [.10, 0, 0], color: wood }); B.rbox(.030, .098, .040, .010, { at: [0, .008, -.238], rot: [.06, 0, 0], color: wood }); B.tube([[.016, .03, -.2], [.05, -.09, -.02], [.05, -.10, .16], [.016, .03, .33]], .0055, { color: '#4d4630' }, 14, 4); return B.build(); },
    rpg: () => { const B = new G.Builder(), y = .09, tube = '#6f7355'; B.cyl(.020, .020, .98, 12, { at: [0, y, .05], rot: [PI / 2, 0, 0], color: tube }); B.cyl(.032, .032, .30, 12, { at: [0, y, .02], rot: [PI / 2, 0, 0], color: '#8a5a33' }); B.cyl(.026, .058, .16, 14, { at: [0, y, -.50], rot: [PI / 2, 0, 0], color: tube }); B.rbox(.024, .10, .034, .010, { at: [0, .012, -.01], rot: [.2, 0, 0], color: '#7a4a28' }); B.rbox(.022, .09, .032, .010, { at: [0, .018, -.15], rot: [.1, 0, 0], color: '#7a4a28' }); B.rbox(.018, .055, .06, .006, { at: [-.032, y + .05, .10], color: '#3a3c3c' }); return B.build(); },
    shot: () => { const B = new G.Builder(); pg7(B, { at: [0, .09, .60], rot: [PI / 2, 0, 0] }, '#939c58'); return B.build(); }
  };
  let M = null; const geos = {}, guns = {}, mats = {};
  G.men = m => { const b = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)); M = { ...m, P: new Uint16Array(b(m.p).buffer), N: new Int8Array(b(m.nm).buffer), id: b(m.id), ao: b(m.ao), si: b(m.si), sw: b(m.sw), I: new Uint16Array(b(m.i).buffer), rest: m.rest.map(v => new V3(...v)) }; };
  const body = k => { if (geos[k]) return geos[k]; const L = LOOKS[k], idOf = i => L.arm && !M.id[i] && Math.abs(M.P[i * 3] / 65535 * M.s + M.lo[0]) > L.arm ? 2 : M.id[i], cols = L.c.map(C), n = M.n, B = new G.Builder(); if (L.hat) hatGeo(L.hat, B, L.hc); const hatN = B.p.length / 3; kitGeo(L, B); const hg = B.p.length ? B.build() : null, hn = B.p.length / 3, N = n + hn, P = new Float32Array(N * 3), Nn = new Float32Array(N * 3), Co = new Float32Array(N * 3), SI = new Uint8Array(N * 4), SW = new Uint8Array(N * 4);
    for (let i = 0; i < n; i++) { const id = idOf(i), c = cols[id], s = (.56 + .44 * M.ao[i] / 255) * (id === 2 ? 1 : .84 + .32 * noise(M.P[i * 3] * .0011, M.P[i * 3 + 1] * .0011 + M.P[i * 3 + 2] * .0007)); for (let j = 0; j < 3; j++) { P[i * 3 + j] = M.P[i * 3 + j] / 65535 * M.s + M.lo[j]; Nn[i * 3 + j] = M.N[i * 3 + j] / 127; } const y = P[i * 3 + 1], mud = smooth(.62, .1, y) * .5 * noise(P[i * 3] * 20 + 9, y * 16); Co[i * 3] = lerp(c.r * s, .12, mud); Co[i * 3 + 1] = lerp(c.g * s, .075, mud); Co[i * 3 + 2] = lerp(c.b * s, .042, mud); }
    SI.set(M.si); SW.set(M.sw); if (hg) { P.set(hg.attributes.position.array, n * 3); Nn.set(hg.attributes.normal.array, n * 3); Co.set(hg.attributes.color.array, n * 3); for (let i = n; i < N; i++) { SI[i * 4] = i < n + hatN ? HEAD : CHEST; SW[i * 4] = 255; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); g.setAttribute('color', new THREE.BufferAttribute(Co, 3)); const K = new Uint8Array(N * 2); for (let i = 0; i < n; i++) { K[i * 2] = idOf(i) === 2 ? 255 : 0; K[i * 2 + 1] = idOf(i) < 2 ? 255 : 0; } if (L.hat === 'cone') for (let i = n; i < n + hatN; i++) K[i * 2] = K[i * 2 + 1] = 255; g.setAttribute('aK', new THREE.BufferAttribute(K, 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(SI, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(SW, 4, true)); const ix = new Uint16Array(M.I.length + hn); ix.set(M.I); for (let i = 0; i < hn; i++) ix[M.I.length + i] = n + i; g.setIndex(new THREE.BufferAttribute(ix, 1)); g.boundingSphere = new THREE.Sphere(new V3(0, .8, 0), 1.7); return geos[k] = g; };
  // faces and cloth are drawn on in the figure's rest pose, so they stay put as it moves: sockets, brows, nose, mouth, and folds that gather at the joints
  const DRESS = s => { s.uniforms.uAmbL = G.U.uAmbL; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aK;varying vec2 vK;varying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=aK;vRest=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 vK;varying vec3 vRest;uniform vec3 uAmbL;
      float mh(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
      float mn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(mh(i),mh(i+vec3(1,0,0)),f.x),mix(mh(i+vec3(0,1,0)),mh(i+vec3(1,1,0)),f.x),f.y),mix(mix(mh(i+vec3(0,0,1)),mh(i+vec3(1,0,1)),f.x),mix(mh(i+vec3(0,1,1)),mh(i+vec3(1,1,1)),f.x),f.y),f.z);}
      float blob(vec2 p,vec2 c,vec2 r){vec2 q=(p-c)/r;return exp(-dot(q,q));}
      float cloth(vec3 p){float w=mn(p*7.);float a=mn(vec3(p.x*13.,p.y*34.+w*5.,p.z*13.)),b=mn(vec3(p.x*30.+w*4.,p.y*15.,p.z*30.)+7.);a=1.-abs(a*2.-1.);b=1.-abs(b*2.-1.);
        float j=.45+.9*exp(-pow((p.y-.50)/.09,2.))+.7*exp(-pow((p.y-.12)/.08,2.))+.7*exp(-pow((p.y-1.0)/.07,2.))+.6*exp(-pow((abs(p.x)-.36)/.07,2.));return (a*.62+b*.38)*j;}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      {float near=clamp(1.6-length(vViewPosition)*.007,0.,1.);diffuseColor.rgb*=1.+smoothstep(18.,50.,length(vViewPosition))*(vK.x>.5?.25:.55);
        if(vK.x>.5&&vK.y>.5){float r=length(vRest.xz),a=atan(vRest.x,vRest.z);float ring=.5+.5*sin(r*310.),rib=smoothstep(.86,1.,abs(sin(a*8.)));diffuseColor.rgb*=mix(1.,(.74+.26*ring)*(1.-.16*rib)*(.78+.36*mn(vec3(a*22.,r*46.,3.))),near);}
        else if(vK.y>.5){float f=cloth(vRest);diffuseColor.rgb*=mix(1.,.70+.52*f,near);diffuseColor.rgb*=.93+.14*mn(vRest*260.)*near;}
        else if(vK.x>.5&&vRest.y>1.44&&abs(vRest.x)<.1&&vRest.z>.0){vec2 p=vec2(abs(vRest.x),vRest.y);float fr=smoothstep(.015,.055,vRest.z);vec3 c=diffuseColor.rgb;
          c*=1.-.50*fr*blob(p,vec2(.031,1.568),vec2(.021,.011));                                     // sockets
          c*=1.-.72*fr*blob(p,vec2(.032,1.584),vec2(.017,.0042));                                    // brows
          float eye=fr*smoothstep(1.,.75,length((p-vec2(.031,1.566))/vec2(.0125,.0052)));c=mix(c,vec3(.42,.39,.35),eye*.75);c=mix(c,vec3(.02,.013,.01),fr*smoothstep(1.,.6,length((p-vec2(.030,1.566))/vec2(.0055,.0058)))); 
          c*=1.-.62*fr*blob(p,vec2(.031,1.572),vec2(.014,.0022));
          c*=1.-.34*fr*blob(p,vec2(.0165,1.532),vec2(.0065,.015));c*=1.+.20*fr*blob(p,vec2(0.,1.545),vec2(.007,.02));  // nose
          c*=1.-.55*fr*blob(p,vec2(.0,1.517),vec2(.014,.0045));                                      // under it
          c=mix(c,c*vec3(.86,.58,.54),fr*.8*blob(p,vec2(0.,1.497),vec2(.022,.0075)));c*=1.-.6*fr*blob(p,vec2(0.,1.4985),vec2(.022,.0018)); // mouth
          c*=1.-.30*blob(p,vec2(.060,1.515),vec2(.020,.028));c*=1.-.25*fr*blob(p,vec2(0.,1.483),vec2(.02,.005));c*=.92+.16*mn(vRest*90.);diffuseColor.rgb=mix(diffuseColor.rgb,c,near);}
      }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(vK.y>.5&&vK.x<.5){float k=clamp(1.5-length(vViewPosition)*.010,0.,1.);if(k>0.){float e=.004,f=cloth(vRest);vec3 px=dFdx(vViewPosition),py=dFdy(vViewPosition);float hx=dFdx(f),hy=dFdy(f);vec3 r1=cross(py,normal),r2=cross(normal,px);float det=dot(px,r1);vec3 gr=sign(det)*(hx*r1+hy*r2);normal=normalize(max(abs(det),1e-9)*normal+gr*.011*k);}}`)
      // far off, where folds and faces are too small to see, light catches the edge of him that faces the sky and the sun. It is the same light and shadow as the rest of him, so he is only as bright as where he stands
      .replace('#include <opaque_fragment>', `{float far=smoothstep(18.,50.,length(vViewPosition));vec3 N=normalize(normal),E=normalize(vViewPosition);float rim=1.-abs(dot(N,E));rim*=rim;float up=dot(N,normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz))*.5+.5;outgoingLight+=far*(diffuseColor.rgb*.6+.035)*(uAmbL*(.5*up*up+rim*up*1.1)+directLight.color*(.3183*.9*rim));}
      #include <opaque_fragment>`); }; DRESS.key = 'dress';
  const mat = () => mats.m || (mats.m = G.mat(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), DRESS));
  const gmat = () => mats.g || (mats.g = G.mat(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, metalness: .25 })));

  // ---- posing ----
  const a = new V3(), b = new V3(), c = new V3(), d = new V3(), e = new V3(), f3 = new V3(), g3 = new V3(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), eu = new THREE.Euler(), m4 = new THREE.Matrix4(), X = new V3(1, 0, 0), Y = new V3(0, 1, 0);
  // ways to end up on the ground. hip, bend, head: how the body is turned, curved, and which way he looks. arm: out, up from the chest. leg: out, how far the foot is from the hip, how much the knee falls to the side, toes
  const LIES = [
    { hip: .10, bend: .06, head: .8, arm: [[.46, .10], [.30, -.42]], leg: [[.17, .80, .1, .7], [.22, .62, 1, .9]] },
    { hip: -.16, bend: -.10, head: -.9, arm: [[.30, .44], [.50, -.16]], leg: [[.30, .56, 1, 1.0], [.12, .80, .1, .5]] },
    { hip: .05, bend: .12, head: .5, arm: [[.34, -.40], [.36, .38]], leg: [[.24, .79, .2, .9], [.20, .78, .1, .7]] },
    { hip: .30, bend: -.14, head: -.6, arm: [[.40, -.22], [.52, .04]], leg: [[.10, .74, .6, .3], [.26, .70, .9, .8]] }
  ];
  const euler = (x, y, z, o = 'YXZ') => q0.setFromEuler(eu.set(x, y, z, o));
  class Man {
    constructor(role = 'vc') { const k = this.look = G.pick(ROLE[role] || ROLE.vc), arm = role === 'rpg' ? 'rpg' : 'ak', R = M.rest; this.arm = arm; this.bones = R.map((r, i) => { const n = new THREE.Bone(); n.position.copy(r); if (M.par[i] >= 0) n.position.sub(R[M.par[i]]); return n; }); M.par.forEach((p, i) => { if (p >= 0) this.bones[p].add(this.bones[i]); });
      this.g = new THREE.Group(); this.mesh = new THREE.SkinnedMesh(body(k), mat()); this.mesh.add(this.bones[0]); this.bones[0].updateMatrixWorld(true); this.mesh.bind(new THREE.Skeleton(this.bones), new THREE.Matrix4()); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.g.add(this.mesh); const S = 1.36; this.g.scale.setScalar(S * (.96 + Math.random() * .07));
      this.gun = new THREE.Mesh(guns[arm] || (guns[arm] = GUNS[arm]()), gmat()); this.gun.castShadow = true; this.g.add(this.gun); this.gs = 1; if (arm === 'rpg') { this.gun.scale.setScalar(this.gs = 1.2); this.shot = new THREE.Mesh(guns.shot || (guns.shot = GUNS.shot()), gmat()); this.shot.castShadow = true; this.gun.add(this.shot); } this.muz = arm === 'rpg' ? new V3(0, .09, .85) : new V3(0, .05, .68);
      this.s = { hy: .93, lean: 0, yaw: 0, tw: 0, roll: 0, cr: 0, aim: 0, el: 0, kn: 0, kick: 0, limp: 0, hx: 0 }; this.w = [...Array(16)].map(() => new THREE.Quaternion()); this.p = [...Array(16)].map(() => new V3()); this.hands = [new V3(), new V3()]; this.lie = G.pick(LIES); this.crouch = Math.random() * .8; this.ph = Math.random() * 6; }
    // world (group-space) orientation of a bone, children read it
    set(i, q) { const p = M.par[i]; this.w[i].copy(q); if (p >= 0) { this.bones[i].quaternion.copy(q1.copy(this.w[p]).invert()).multiply(q); this.p[i].copy(this.bones[i].position).applyQuaternion(this.w[p]).add(this.p[p]); } else { this.bones[i].quaternion.copy(q); this.p[i].copy(this.bones[i].position); } }
    // two-bone limb from joint i reaching for point t, elbow or knee pushed towards pole
    limb(i, t, pole, endQ) { const R = M.rest, l1 = R[i + 1].distanceTo(R[i]), l2 = R[i + 2].distanceTo(R[i + 1]), p = M.par[i]; this.p[i].copy(this.bones[i].position).applyQuaternion(this.w[p]).add(this.p[p]); const o = this.p[i], D = d.copy(t).sub(o); let L = D.length(); const mx = (l1 + l2) * .995; if (L > mx) { D.multiplyScalar(mx / L); L = mx; } L = Math.max(L, Math.abs(l1 - l2) + .02); D.normalize(); const ca = clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1), sa = Math.sqrt(1 - ca * ca); e.copy(pole).addScaledVector(D, -pole.dot(D)).normalize(); const kx = f3.copy(o).addScaledVector(D, l1 * ca).addScaledVector(e, l1 * sa), tx = g3.copy(o).addScaledVector(D, L);
      this.aimBone(i, a.copy(R[i + 1]).sub(R[i]), b.copy(kx).sub(o), e); this.aimBone(i + 1, a.copy(R[i + 2]).sub(R[i + 1]), b.copy(tx).sub(kx), e); this.set(i + 2, endQ || this.w[i + 1]); }
    aimBone(i, rest, dir, pole) { // turn the rest direction onto dir, keeping the pole side facing the pole
      rest.normalize(); dir.normalize(); const rp = i >= 10 ? c.set(0, 0, 1) : c.set(0, 0, -1); rp.addScaledVector(rest, -rp.dot(rest)).normalize(); const dp = this._dp || (this._dp = new V3()); dp.copy(pole).addScaledVector(dir, -pole.dot(dir)).normalize(); const r3 = this._r3 || (this._r3 = new V3()), d3 = this._d3 || (this._d3 = new V3()), A = this._A || (this._A = new THREE.Matrix4()), Bm = this._B || (this._B = new THREE.Matrix4()); r3.crossVectors(rest, rp); d3.crossVectors(dir, dp); A.makeBasis(rest, rp, r3); Bm.makeBasis(dir, dp, d3); A.transpose(); Bm.multiply(A); q2.setFromRotationMatrix(Bm); this.set(i, q2); }
    // st: { mode: run | aim | dead, ph, speed, kneel, el, wade, dt, fall, back }. fall goes 0 to 1: knees give way first, then the whole man tips over and ends up lying in one of a few ways (this.lie)
    pose(st) { const s = this.s, dt = st.dt, k = (r) => 1 - Math.exp(-r * dt), dead = st.mode === 'dead', run = st.mode === 'run', to = (n, v, r = 10) => { s[n] += (v - s[n]) * k(r); }; const cr = this.crouch;
      to('aim', st.mode === 'aim' ? 1 : 0, 11); to('kn', st.mode === 'aim' && st.kneel ? 1 : 0, 9); to('el', st.el || 0, 9); to('limp', dead ? 1 : 0, 7); to('run', run ? 1 : 0, 9); s.run = s.run || 0; s.kick = Math.max(0, s.kick - dt * 9);
      const ph = st.ph, sn = Math.sin(ph), cs = Math.cos(ph), R = s.run, A = s.aim * (1 - s.limp), K = s.kn * (1 - s.limp), Lm = s.limp, T = this.ph += dt;
      const L = this.lie, u = dead ? st.fall || 0 : 0, down = smooth(.38, 1, u), sag = dead ? Math.sin(PI * clamp(u / .8)) : 0, zg = st.back ? -.15 : .13; // zg: where the ground is, front to back, once he lies on it
      // hips
      const bob = Math.abs(Math.sin(ph + .5)) * .055 * R, hy = lerp(lerp(.895, .86 - cr * .09 + bob, R), lerp(.86, .50, K), A) * (1 - Lm) + Lm * lerp(.90 - sag * .30, .90, down); s.hy += (hy - s.hy) * k(16); this.bones[0].position.set(0, s.hy, lerp(0, -.02, A) + sag * (1 - down) * (st.back ? -.16 : .06));
      const lean = R * (.20 + cr * .30) + A * (.04 - s.el * .10) + sag * (st.back ? .20 : .42) + down * (st.back ? .05 : -.04), twist = R * .16 * cs, ty = A * -.42;
      this.set(HIPS, euler(lean * .45, twist + ty * .55 + down * L.hip, R * .05 * sn)); this.set(SPINE, euler(lean * .8, twist * .1 + ty * .8 + down * L.hip * .4, down * L.bend * .5)); this.set(CHEST, euler(lean - A * s.el * .34 - s.kick * .05, -twist * 1.2 + ty, -R * .04 * sn + down * L.bend));
      this.set(HEAD, euler(lerp(R * -.02 + sag * .4 - down * (st.back ? .12 : .20), -s.el * .72 + .06, A), A * -.10 + R * Math.sin(T * 1.7) * .25 + down * L.head, A * -.16 + down * L.bend));
      // weapon, in the figure's own space
      const G1 = this.gun; if (!this.dropped) { a.set(-.02, -.05, .235).lerp(b.set(.0, .0, 0), 0); const ch = this.p[CHEST]; const rq = q2.copy(euler(.15 + R * .10 + .05 * sn * R, 1.10, -.5)); const pq = this._pq || (this._pq = new THREE.Quaternion()), rp = this._rp || (this._rp = new V3()); pq.copy(rq); rp.set(-.10, ch.y - .10 + .018 * Math.sin(ph * 2) * R, ch.z + .235);
        const aq = this._aq || (this._aq = new THREE.Quaternion()); aq.copy(euler(-s.el + s.kick * .06, 0, 0)); const ap = b.set(-.085, .150, this.arm === 'rpg' ? .19 : .285 - s.kick * .035).applyQuaternion(q1.setFromAxisAngle(X, -s.el * .8)); ap.x += ch.x; ap.y += ch.y; ap.z += ch.z; if (this.arm === 'rpg') { ap.y += .02; ap.x -= .055; }
        G1.position.copy(rp).lerp(ap, smooth(0, 1, s.aim)); G1.quaternion.copy(pq).slerp(aq, smooth(0, 1, s.aim)); }
      // arms: right hand on the grip, left on the fore-end; limp when hit
      const swing = i => { const w = L.arm[i], sd = i ? -1 : 1, y = this.p[CHEST].y; return c.set(sd * lerp(.34, w[0], down), y + lerp(-.12, w[1], down), this.p[CHEST].z + lerp(.16, zg + (st.back ? .06 : -.06), down)); }; const hr = this._hr || (this._hr = new V3()), hl = this._hl || (this._hl = new V3()), hq = this._hq || (this._hq = new THREE.Quaternion());
      hr.set(0, -.02, -.03).multiplyScalar(this.gs).applyQuaternion(G1.quaternion).add(G1.position); hl.set(0, .015, this.arm === 'rpg' ? .16 : .30).multiplyScalar(this.gs).applyQuaternion(G1.quaternion).add(G1.position); if (dead) { const h = this.hands, q = k(11); hr.copy(h[1].lerp(swing(1), q)); hl.copy(h[0].lerp(swing(0), q)); } else { this.hands[1].copy(hr); this.hands[0].copy(hl); }
      this.limb(ARM[1], hr, a.set(-.75, lerp(-.75, -.35, down), lerp(-.35, zg * 3, down)).normalize().clone()); this.limb(ARM[0], hl, a.set(.55, lerp(-.85, -.35, down), lerp(-.15, zg * 3, down)).normalize().clone());
      // legs
      for (let i = 0; i < 2; i++) { const sd = i ? -1 : 1, p = ph + (i ? PI : 0), th = .10 + (.72 - cr * .05) * Math.cos(p), sw = Math.sin(p) < 0 ? -Math.sin(p) : 0, kn = .30 + cr * .45 + 1.45 * sw, l1 = .402, l2 = .417, hx = sd * .086;
        const thA = th + cr * .28, ry = -Math.cos(thA) * l1 - Math.cos(thA - kn) * l2, rz = Math.sin(thA) * l1 + Math.sin(thA - kn) * l2; const foot = this._f || (this._f = [new V3(), new V3()]), F = foot[i]; F.set(hx, s.hy + ry, rz); if (F.y < .085) F.y = .085;
        const stand = b.set(sd * .13, .085, sd > 0 ? .20 : -.16); if (K > .001) stand.lerp(c.set(sd > 0 ? .15 : -.12, sd > 0 ? .085 : .10, sd > 0 ? .30 : -.42), K); F.lerp(stand, 1 - R); const G2 = L.leg[i]; if (down > 0) F.lerp(c.set(sd * G2[0], s.hy - G2[1], zg + (st.back ? .06 : -.06)), down);
        const roll = R * (sw * 1.05 - .35 * Math.max(0, Math.cos(p))) * (1 - down) + K * (i ? 1.15 : 0) * (1 - down) + down * (st.back ? .25 : 1.25); this.limb(LEG[i], F, a.set(sd * lerp(.10, G2[2], down), 0, lerp(1, G2[2] > .5 ? .25 : 1, down)).normalize().clone(), (this._fq || (this._fq = new THREE.Quaternion())).setFromEuler(eu.set(roll, sd * lerp(.12 * (1 - R), G2[3], down), 0, 'YXZ'))); }
    }
    load(on) { if (this.shot) this.shot.visible = on; }
    muzzle(out) { return this.gun.localToWorld(out.copy(this.muz)); }
    drop() { if (this.dropped) return null; this.dropped = true; const G1 = this.gun, w = new V3(), q = new THREE.Quaternion(), s = new V3(); G1.updateWorldMatrix(true, false); G1.matrixWorld.decompose(w, q, s); this.g.remove(G1); G1.position.copy(w); G1.quaternion.copy(q); G1.scale.copy(s); return G1; }
  }
  G.models = G.models || {}; G.Man = Man;
  // one of every look and rifle, for warming up the graphics card before the first contact
  G.everyMan = () => LOOKS.map((_, k) => { const m = new Man(Object.keys(ROLE).find(r => ROLE[r].includes(k))); m.mesh.geometry = body(k); return m; });
}
