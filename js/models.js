// Aircraft, the door gun, and the things in the camps that break. The buildings are in camp.js. Shapes and textures come from tools/bl.
{
  const { lerp, noise, clamp, smooth } = G, PI = Math.PI;
  const mats = {};
  const lam = () => mats.lam || (mats.lam = G.mat(new THREE.MeshLambertMaterial({ vertexColors: true })));
  const mesh = (B, m, sh = true) => { const o = new THREE.Mesh(B.build ? B.build() : B, m); o.castShadow = sh; o.receiveShadow = true; return o; };
  G.models = {}; G.bladeMats = new Set();

  // ---------- the Huey from outside ----------
  // nose work drawn in the craft's own space (x forward, y up): door post, sliding pane, seams, handle, chin window, streaks, and a cockpit you can see into
  // see: 0 distant ships, crew painted behind the glass; 1 the ship you ride in, glass cut away; 2 that ship's glass on its own
  const cockpit = see => { const f = s => { s.uniforms.uAmbL = G.U.uAmbL;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO,vE;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;vE=(inverse(modelMatrix)*vec4(cameraPosition,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vO,vE;uniform vec3 uAmbL;float gGl;vec3 gIn;
      float ln(float d,float w){float a=max(fwidth(d),.0015);return 1.-smoothstep(w,w+a*1.5,abs(d));}
      float bx(vec2 p,vec2 c,vec2 h,float r){vec2 q=abs(p-c)-h+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
      float ed(float d){float a=max(fwidth(d),.002);return 1.-smoothstep(-a,a,d);}
      float hs(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
      float vs(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+1.),f.x),f.y);}
      // the inside, followed along the line of sight: far window, far pilot, near pilot, dash
      vec3 cabin(vec3 o,vec3 d){vec3 c=vec3(.030,.032,.028);float sz=sign(d.z);
        if(abs(d.z)>.02){float t=(sz*1.12-o.z)/d.z;vec2 p=(o+d*t).xy;float w=ed(bx(p,vec2(1.80,.50),vec2(.46,.42),.12));vec3 out_=mix(vec3(.10,.13,.06),vec3(.62,.68,.72),smoothstep(-.08,.10,d.y+.03));c=mix(c,out_,w*.9);
          for(int i=0;i<2;i++){float zp=(i==0?.52:-.52)*sz;t=(zp-o.z)/d.z;if(t<0.)continue;p=(o+d*t).xy;float seat=ed(bx(p,vec2(1.36,-.02),vec2(.10,.46),.07));float tor=ed(bx(p+vec2((p.y+.05)*.10,0.),vec2(1.60,-.06),vec2(.17,.33),.13)),arm=ed(bx(vec2(p.x*.93+p.y*.36,p.y*.93-p.x*.36),vec2(1.60,-.75),vec2(.27,.065),.06));float hd=ed(length((p-vec2(1.63,.44))*vec2(1.,.92))-.165),vis=ed(bx(p,vec2(1.735,.42),vec2(.07,.055),.03));
            float sh=.65+.5*smoothstep(-.3,.6,p.y);c=mix(c,vec3(.050,.052,.044),seat);c=mix(c,vec3(.105,.110,.060)*sh,max(tor,arm));c=mix(c,vec3(.125,.130,.075)*(.7+.6*smoothstep(.3,.62,p.y)),hd);c=mix(c,vec3(.025),vis*hd);}}
        if(d.x>.02){float t=(2.35-o.x)/d.x;vec3 p=o+d*t;if(t>0.)c=mix(c,vec3(.018),ed(bx(vec2(p.z,p.y),vec2(0.,-.1),vec2(.8,.24),.06)));}return c;}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
      gGl=0.;gIn=vec3(0.);if(vO.x>1.20){float side=smoothstep(.55,.72,abs(vO.z)),gl=step(roughnessFactor,.13),near=clamp(1.5-length(vViewPosition)*.02,0.,1.);vec2 p=vO.xy;
        vec3 paint=vec3(.072,.078,.040);
        // chin windows
        float ch=bx(vec2(p.x-(p.y+.40)*.45,p.y),vec2(2.66,-.40),vec2(.27,.135),.11),rim=ln(ch,.022);float inC=ed(ch)*step(.22,abs(vO.z));gl=max(gl,inC);
        // door post leaning with the windscreen, the pane that slides in the door window
        float post=side*ln(p.x-2.20+(p.y-.05)*.33,.030),lead=side*ln(p.x-1.74+(p.y)*.02,.011),rail=0.;
        float fr=gl*max(post,lead*step(p.y,1.));gl*=1.-fr;gl*=1.-rim;diffuseColor.rgb=mix(diffuseColor.rgb,paint*mix(1.,.55,lead*(1.-post)),fr);diffuseColor.rgb=mix(diffuseColor.rgb,paint*.45,rim*step(.22,abs(vO.z))*(1.-inC*.3));roughnessFactor=mix(roughnessFactor,.62,max(fr,rim));metalnessFactor*=1.-max(fr,rim);
        float body=1.-gl;
        // door seam, hinges, handle, rivets
        float dr=abs(bx(p,vec2(1.785,.22),vec2(.485,.78),.10)),seam=side*(1.-smoothstep(.006,.006+max(fwidth(dr),.003)*1.4,dr))*body*step(p.y,.02);float hin=side*max(ed(bx(p,vec2(2.275,-.10),vec2(.030,.050),.01)),ed(bx(p,vec2(2.275,-.40),vec2(.030,.050),.01)));float han=side*ed(bx(p,vec2(1.44,-.10),vec2(.075,.016),.012));
        vec2 rv=vec2(fract(p.x*13.),fract(p.y*13.));float rl=max(1.-smoothstep(.004,.008,length(vec2((rv.x-.5)/13.,p.y+.02))),1.-smoothstep(.004,.008,length(vec2(p.x-2.33,(rv.y-.5)/13.))))*side*near;
        diffuseColor.rgb*=1.-.72*seam;diffuseColor.rgb*=1.-.35*rl*body;diffuseColor.rgb=mix(diffuseColor.rgb,paint*1.35,hin*body*.8);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.02),han*body);
        // rain streaks, scuffs, dust kicked up on the belly
        float st=vs(vec2(p.x*24.+vO.z*9.,p.y*1.7))*.6+vs(vec2(p.x*61.,p.y*3.1))*.4,sc=vs(p*7.+vO.z*5.)*.6+vs(p*23.)*.4;diffuseColor.rgb*=mix(1.,(.74+.42*st)*(.82+.32*sc),body*(1.-fr)*near);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.120,.075,.042),body*.42*smoothstep(-.28,-.72,p.y)*(.4+.9*sc));roughnessFactor=mix(roughnessFactor,clamp(roughnessFactor*.9+.18*sc+.10,0.,1.),body);
        ${see === 1 ? 'if(gl>.5)discard;' : see === 2 ? 'if(gl<=.5)discard;diffuseColor.a=.30;diffuseColor.rgb=vec3(.012,.016,.014);roughnessFactor=.06;metalnessFactor=0.;' : `if(gl>.01){vec3 d=normalize(vO-vE);gGl=gl;gIn=cabin(vO,normalize(d*vec3(1.,1.,1.)));if(p.y<-.15)gIn*=.45;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.006,.008,.008),gl);roughnessFactor=mix(roughnessFactor,.07,gl);metalnessFactor*=1.-gl;}`}
      }${see === 2 ? 'else discard;' : ''}`)
      .replace('#include <opaque_fragment>', `outgoingLight+=gIn*gGl*(uAmbL*1.5+uSunCol*.30*uAmb)*.45;\n#include <opaque_fragment>`); }; f.key = 'cockpit' + see; return f; };
  const hull = k => mats['h_' + k] || (mats['h_' + k] = G.mat(new THREE.MeshStandardMaterial({ map: G.tex[k + '_c'], aoMap: G.tex[k + '_r'], roughnessMap: G.tex[k + '_r'], metalnessMap: G.tex[k + '_r'], roughness: 1, metalness: 1, envMapIntensity: 1.1 }), k === 'huey' ? cockpit(0) : undefined));
  G.models.huey = () => { const g = new THREE.Group(); g.add(mesh(G.sculpt.huey, hull('huey')));
    const rotor = new THREE.Group(), blades = G.models.blades(7.3, .22, .9), hub = mesh(G.sculpt.hub, hull('hub')); blades.position.y = .03; rotor.add(blades, hub); rotor.position.set(-.35, 2.38, 0); g.add(rotor);
    const tail = G.models.blades(1.3, .7, .5); tail.children[0].rotation.x = tail.children[1].rotation.x = PI / 2; tail.position.set(-8.18, 2.30, -.34); g.add(tail);
    g.userData.spin = t => { rotor.rotation.y = t * 21; tail.rotation.z = t * 60; }; return g; };
  // ---------- the crew, for close-ups: two door gunners on their M60s and two pilots (tools/crew) ----------
  const kit = k => mats['k_' + k] || (() => { const arms = k === 'arms', m = new THREE.MeshStandardMaterial({ map: G.tex[k + '_c'], aoMap: G.tex[k + '_r'], roughnessMap: G.tex[k + '_r'], metalnessMap: G.tex[k + '_r'], normalMap: G.tex[k + '_n'] || null, roughness: 1, metalness: 1, color: arms ? new THREE.Color(1, .86, .62) : 0xffffff, side: arms ? THREE.DoubleSide : THREE.FrontSide }); return mats['k_' + k] = G.mat(m); })();
  const part_ = (g, keep) => { const I = g.index.array, o = new THREE.BufferGeometry(), J = []; for (let t = 0; t < I.length; t += 3) if (keep(t / 3, I[t], I[t + 1], I[t + 2])) J.push(I[t], I[t + 1], I[t + 2]); for (const k in g.attributes) o.setAttribute(k, g.attributes[k]); o.setIndex(J); o.boundingSphere = g.boundingSphere; return o; };
  let bare, hands, mount, rounds, cords;
  // the plain boxes that stood in for a cabin inside the airframe: gone here, since the camera flies through the real one (tools/cabin)
  const STAND = [...[6248, 6464, 6896, 6788, 7220, 6572, 7004, 6140, 6356, 7436, 7692, 7948, 7328, 7584, 7840, 6680, 7112, 9552, 11332, 11764, 9660, 11440, 9768, 11548, 11656].map(a => [a, 108]), ...[7544, 7564, 7800, 7820, 8056, 8076].map(a => [a, 20])];
  G.models.crewed = () => { const h = G.models.huey(), X = -.62;
    if (!bare) { const dead = new Uint8Array(G.sculpt.huey.index.count / 3); for (const [a, n] of [...G.crewDrop, ...STAND]) dead.fill(1, a, a + n); bare = part_(G.sculpt.huey, t => !dead[t]); const z = G.sculpt.arms.attributes.position; hands = part_(G.sculpt.arms, (t, a, b, c) => Math.max(z.getZ(a), z.getZ(b), z.getZ(c)) < .425);
      const B = new G.Builder(), al = '#3f403a', od = '#303420', z0 = -1.59; // pintle post, its arm back to the sill, and a canvas seat on tubes
      B.cyl(.019, .019, .40, 12, { at: [X, -.53, z0], color: '#1d1e1c' }); B.cyl(.030, .030, .07, 14, { at: [X, -.715, z0], color: od }); for (const s of [-1, 1]) { B.tube([[X + s * .02, -.72, z0], [X + s * .10, -.76, -1.40], [X + s * .17, -.80, -1.17]], .016, { color: od }, 8, 8); B.rbox(.09, .012, .09, .003, { at: [X + s * .17, -.812, -1.16], color: od }); } B.tube([[X, -.56, z0], [X, -.70, -1.36], [X, -.80, -1.18]], .011, { color: od }, 8, 8);
      B.rbox(.45, .034, .44, .016, { at: [X, -.428, -.52], color: '#2c2f1d', shade: p => .75 + .4 * noise(p.x * 26, p.z * 26) }); for (const s of [-1, 1]) { B.cyl(.013, .013, .50, 10, { at: [X + s * .235, -.43, -.52], rot: [PI / 2, 0, 0], color: al }); for (const q of [-.30, -.74]) B.cyl(.012, .012, .40, 10, { at: [X + s * .235, -.63, q], color: al }); } mount = B.build();
      const ink = '#121312', aft = -1.30; // helmet cord: a straight lead, a coil that sags, and a plug in the intercom box on the bulkhead (z mirrored for the right-hand man)
      cords = [-1, 1].map(q => { const C = new G.Builder(), at = (x, y, z) => new THREE.Vector3(x, y, z * q), c = new THREE.CatmullRomCurve3([at(-.700, .340, -.700), at(-.735, .285, -.615), at(-.815, .185, -.545), at(-.95, .145, -.525), at(-1.09, .235, -.535), at(aft + .032, .385, -.54)]), pts = [], n = 620, a = new THREE.Vector3(), b = new THREE.Vector3(), t = new THREE.Vector3(), up = new THREE.Vector3(0, 0, 1);
        for (let i = 0; i <= n; i++) { const u = i / n; c.getPointAt(u, a); c.getTangentAt(u, t); b.crossVectors(t, up).normalize(); const w = .0105 * smooth(.20, .27, u) * (1 - smooth(.86, .93, u)), k = (u - .2) * 52 * PI * 2, e = new THREE.Vector3().crossVectors(t, b); pts.push([a.x + (b.x * Math.cos(k) + e.x * Math.sin(k)) * w, a.y + (b.y * Math.cos(k) + e.y * Math.sin(k)) * w, a.z + (b.z * Math.cos(k) + e.z * Math.sin(k)) * w]); }
        C.tube(pts, .0031, { color: ink }, 620, 5); C.rbox(.050, .105, .085, .006, { at: [aft + .012, .445, .54 * q], color: '#2b2d28' }); C.cyl(.010, .012, .032, 12, { at: [aft + .032, .388, .54 * q], color: '#0d0e0d' }); for (const z of [-.022, .022]) C.cyl(.010, .010, .016, 14, { at: [aft + .042, .462, .54 * q + z], rot: [0, 0, PI / 2], color: '#0c0c0c' }); return C.build(); });
      const src = G.models.m60().children.find(c => c.isInstancedMesh); rounds = src; }
    h.children[0].geometry = bare; const hm = o => { const m = hull('huey').clone(); Object.assign(m, o); return m; }; h.children[0].material = G.mat(hm({ side: THREE.DoubleSide }), cockpit(1)); { const gl = mesh(bare, G.mat(hm({ transparent: true, depthWrite: false }), cockpit(2)), false); gl.renderOrder = 3; h.add(gl); } const crew = new THREE.Group(), NECK = [X, .275, -.725]; h.add(crew); h.userData.crew = crew;
    const man = (turn, nod, gun) => { const g = new THREE.Group(), hd = new THREE.Group(), m = mesh(G.sculpt.crew_head, kit('crew_head')); g.add(mesh(G.sculpt.crew_body, kit('crew_body'))); m.position.set(-NECK[0], -NECK[1], -NECK[2]); hd.position.set(...NECK); hd.rotation.set(nod, turn, 0, 'YXZ'); hd.add(m); g.add(hd); g.userData.head = hd;
      if (gun) { const w = new THREE.Group(); w.position.set(X, 0, -1.59); const b = new THREE.InstancedMesh(G.sculpt.round, kit('round'), rounds.count); b.instanceMatrix.copy(rounds.instanceMatrix); w.add(mesh(G.sculpt.gun, kit('gun')), mesh(hands, kit('arms')), b); g.add(w, mesh(mount, lam())); } crew.add(g); return g; };
    crew.userData.left = man(0, 0, true); const r = crew.userData.right = man(-.38, -.05, true); r.rotation.y = PI; r.position.x = 2 * X;
    for (const c of cords) crew.add(mesh(c, lam())); h.add(h.userData.cabin = G.models.cabinFor());
    for (const s of [-1, 1]) { const p = man(s * .12, .04, false); p.rotation.y = -PI / 2; p.position.set(1.66 - .80, -.02, s * .52 - X); } // nose-forward, behind their armoured seats
    return h; };
  const discT = () => mats.discT || (mats.discT = G.canvas(256, 256, (c, w) => { const g = c.createRadialGradient(128, 128, 8, 128, 128, 127); g.addColorStop(0, 'rgba(20,20,16,.5)'); g.addColorStop(.2, 'rgba(24,24,20,.22)'); g.addColorStop(.9, 'rgba(30,30,24,.17)'); g.addColorStop(.93, 'rgba(60,54,36,.13)'); g.addColorStop(.99, 'rgba(60,54,36,.06)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, w, w); }));
  G.models.blades = (r, sweep, op) => { const g = new THREE.Group(), P = [], C = [], I = [], NR = 10, NA = 14, c = G.hdr ? 1 : 1; for (const s of [0, PI]) { const o = P.length / 3; for (let i = 0; i <= NR; i++) for (let j = 0; j <= NA; j++) { const q = i / NR * r + .25, a = s + (j / NA - .5) * (sweep + .5 / q), e = Math.min(1, Math.min(j, NA - j) / NA * 3.2), w = Math.min(1, .55 / (q * sweep + .3)); P.push(Math.cos(a) * q, 0, Math.sin(a) * q); const tip = q > r * .955; C.push(...(tip ? r < 2 ? [.13, .11, .05] : [.42, .30, .07] : [.028, .03, .024]), e * e * (3 - 2 * e) * Math.min(1, w * 1.9)); } for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = o + i * (NA + 1) + j; I.push(a, a + 1, a + NA + 1, a + 1, a + NA + 2, a + NA + 1); } }
    const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); b.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); b.setIndex(I); const m = new THREE.Mesh(b, G.mat(new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide }))); m.renderOrder = 6; const dd = G.models.disc(r); G.bladeMats.add(m.material); G.bladeMats.add(dd.material); g.add(m, dd); return g; };
  G.models.disc = r => { const d = new THREE.Mesh(new THREE.CircleGeometry(r, 48).rotateX(-PI / 2), G.mat(new THREE.MeshBasicMaterial({ map: discT(), transparent: true, depthWrite: false, side: THREE.DoubleSide }))); d.renderOrder = 5; return d; };

  // ---------- door frame seen from the gunner's seat (camera near origin, looking out along -Z, nose toward +X) ----------
  // baked parts (tools/bl): colour, AO/roughness/metal and normals come from the bake. Sunlight only gets in through the open door
  const doorLit = s => { G.cabUni(s); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uRigInv;varying vec3 vRig;').replace('#include <project_vertex>', `#include <project_vertex>
    {vec4 rp=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    rp=instanceMatrix*rp;
    #endif
    vRig=(uRigInv*modelMatrix*rp).xyz;}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
    varying vec3 vRig;uniform vec3 uSunR;
    ${G.CABSUN}`)
      .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );directLight.color*=cabSun(vRig,normalize(cross(dFdx(vRig),dFdy(vRig))),uSunR);'))
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif(!(dot(normal,normal)>.25))normal=normalize(vNormal);if(dot(normal,normalize(vViewPosition))<-.2)normal=-normal;')
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(5.));if(!(reflectedLight.directSpecular.r>=0.))reflectedLight.directSpecular=vec3(0.);if(!(reflectedLight.indirectSpecular.r>=0.))reflectedLight.indirectSpecular=vec3(0.);
{float o=mix(.34,1.,smoothstep(.35,-1.05,vRig.z));reflectedLight.indirectDiffuse*=o;reflectedLight.indirectSpecular*=o;
#ifdef USE_AOMAP
reflectedLight.indirectSpecular*=mix(.5,1.,ambientOcclusion);reflectedLight.directDiffuse*=mix(.55,1.,ambientOcclusion);
#endif
}`)
      .replace('#include <opaque_fragment>', 'if(!(dot(outgoingLight,vec3(1.))<60.))outgoingLight=diffuseColor.rgb*.25;outgoingLight=clamp(outgoingLight,0.,6.);\n#include <opaque_fragment>'); };
  doorLit.key = 'door'; G.doorLit = doorLit;
  // what moves or changes on our own gun: how hot the barrel is, the right arm reaching for the charging handle, both hands shaking with the gun
  const GUN = G.gunU = { uHeat: { value: 0 }, uReach: { value: new THREE.Vector3() }, uHands: { value: new THREE.Vector3() } };
  // the gun: worn steel should answer the sky, so bare metal reflects more than the paint and rubber beside it
  const gunLit = s => { doorLit(s); s.uniforms.uHeat = GUN.uHeat; s.uniforms.uNite = G.U.uNite; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb,vOn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOb=position;vOn=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb,vOn;float tn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 h=fract(sin(vec4(dot(i,vec2(12.99,78.2)),dot(i+vec2(1,0),vec2(12.99,78.2)),dot(i+vec2(0,1),vec2(12.99,78.2)),dot(i+1.,vec2(12.99,78.2))))*43758.5);return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);}').replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
    if(vOb.x<-.066&&vOb.x>-.146&&vOb.y>.032&&vOb.y<.1005&&vOb.z>-.068&&vOb.z<.024){vec2 a=vOb.xy-vec2(-.112,.0665);float r=length(a),e=smoothstep(.6,.9,abs(vOn.z)),w=tn2(vOb.xy*260.+vOb.z*300.)*.6+tn2(vOb.xy*700.+vOb.z*90.)*.4;
      float ring=e*(exp(-pow((r-.0235)/.0011,2.))-.8*exp(-pow((r-.0255)/.0011,2.))+.7*exp(-pow((r-.0150)/.0010,2.))-.6*exp(-pow((r-.0168)/.0010,2.))),rib=(1.-e)*sin(vOb.z*720.)*smoothstep(-.06,-.05,vOb.z)*smoothstep(.016,.006,vOb.z);
      float bare=smoothstep(.74,.82,tn2(vOb.xy*130.+vOb.z*200.)*.45+w*.55+.20*smoothstep(.028,.0315,r)*e+.08*rib);vec3 c=vec3(.062,.066,.034)*(.72+.55*w)*(1.+.60*ring+.40*rib);c=mix(c,vec3(.135,.100,.058)*(.7+.5*w),bare*.85);c*=mix(1.,.72,e*smoothstep(.020,.0,r)*.5);
      diffuseColor.rgb=c/1.25;metalnessFactor=.12+.5*bare;roughnessFactor=.62-.18*bare;}
    {float mt=smoothstep(.25,.75,metalnessFactor);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33)))*vec3(.98,1.,1.04),.55*mt)*mix(1.25,2.5,mt);roughnessFactor=clamp(roughnessFactor*mix(1.,.80,mt),.18,1.);}
    if(vOb.x>.030&&vOb.y>.045&&vOb.y<.068&&vOb.z>.0265&&vOb.z<.0435){roughnessFactor=max(roughnessFactor,.66);metalnessFactor=min(metalnessFactor,.45);diffuseColor.rgb*=.6;}`)
      .replace('#include <common>', '#include <common>\nuniform float uHeat,uNite;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
    if(uHeat>.3&&vOb.z<-.135&&vOb.z>-.74){vec2 q=vOb.xy-vec2(0.,.0665);if(dot(q,q)<.00058){float z=vOb.z,T=smoothstep(.3,1.,uHeat)*smoothstep(-.135,-.2,z)*mix(1.,.68,smoothstep(-.26,-.70,z))*(.84+.32*tn2(vec2(z*55.,atan(q.y,q.x)*2.2)))*(.70+.30*smoothstep(-.6,.9,normalize(vOn).y));
      totalEmissiveRadiance+=T*T*mix(vec3(1.3,.040,.003),vec3(2.6,.36,.018),smoothstep(.45,1.,T))*(1.+.35*uNite);diffuseColor.rgb*=1.-.6*T;}}`); }; gunLit.key = 'doorgun';
  // the head of a cartridge: a flat brass disc with a primer set in it, a stamp and a raised rim
  const roundLit = s => { doorLit(s); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOb=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;').replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
    if(vOb.z>.03495){float r=length(vOb.xy),a=atan(vOb.y,vOb.x),aa=fwidth(r)*.7+1e-5,gap=exp(-pow((r-.00232)/.00034,2.)),prim=1.-smoothstep(.0021-aa,.0021+aa,r),lip=smoothstep(.0046,.0053,r),
      stamp=exp(-pow((r-.0037)/.00050,2.))*step(.45,fract(sin(floor(a*2.9)*91.7)*437.5))*step(.3,fract(a*8.));
      vec3 c=diffuseColor.rgb;c=mix(c,vec3(dot(c,vec3(.33)))*vec3(1.14,.97,.66),.55)*.56;c*=mix(1.,1.22,prim)*(1.-.80*gap)*(1.-.45*stamp)*(1.+.45*lip);c*=1.-.30*prim*exp(-pow(r/.0007,2.));
      diffuseColor.rgb=c;roughnessFactor=mix(.52,.38,lip);}`); }; roundLit.key = 'doorround';
  // the gloves: grey leather that has gone brown with oil, darker where fingers press together, with creases at the joints and a stitched seam round each tip
  const armsLit = s => { doorLit(s); s.uniforms.uReach = GUN.uReach; s.uniforms.uHands = GUN.uHands; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;uniform vec3 uReach,uHands;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOb=position;{float w=1.-smoothstep(.43,.73,position.z);transformed+=w*(uHands+uReach*step(0.,position.x));}'); /* the arm has no bones: the far end of the sleeve stays put and the cloth between stretches */
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
    varying vec3 vOb;
    float gh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float gn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+vec2(1,1)),f.x),f.y);}`).replace('#include <map_fragment>', `#include <map_fragment>
    {float ax=abs(vOb.x),w=gn(vOb.xy*160.),leath=smoothstep(-.004,.006,(diffuseColor.r-diffuseColor.g)+.002);float fz=smoothstep(.405,.392,vOb.z)*smoothstep(.108,.094,ax)*step(vOb.y,.098);
      float g=1.;g*=1.-.62*exp(-pow((vOb.y-.0108)/.0021,2.));g*=1.-.62*exp(-pow((vOb.y-.0346)/.0021,2.));g*=1.-.62*exp(-pow((vOb.y-.0574)/.0024,2.));
      float cr=0.;for(int i=0;i<3;i++){float c=.0665+float(i)*.0046+(w-.5)*.0030+.0016*sin(vOb.y*260.);cr+=exp(-pow((ax-c)/.00055,2.))*(.7-.2*float(i))*smoothstep(.25,.6,gn(vec2(vOb.y*420.,float(i)*7.)));}
      float sx=.0535+(w-.5)*.0010,sm=exp(-pow((ax-sx)/.00065,2.)),st=smoothstep(.2,.5,abs(fract(vOb.y*520.)-.5)*2.);
      vec3 c=diffuseColor.rgb;float l=dot(c,vec3(.33));c=mix(c,l*vec3(1.05,1.01,.90),leath*.55);c*=mix(.80,1.18,gn(vOb.xy*70.+vOb.z*90.))*mix(1.,mix(.86,1.12,gn(vOb.xy*900.)),.6);
      c=mix(c,c*g*(1.-.55*min(cr,1.))*(1.-.50*sm)+l*vec3(.55,.50,.40)*sm*st*.55,fz);diffuseColor.rgb=c*(1.+1.8*smoothstep(.39,.45,vOb.z)*(1.-.6*smoothstep(.52,.64,vOb.z)));}`).replace('#include <aomap_fragment>', THREE.ShaderChunk.aomap_fragment.replace('* aoMapIntensity', '* aoMapIntensity * (1.-.75*smoothstep(.41,.47,vOb.z))')); }; armsLit.key = 'doorarms'; /* the bake shut the cuffs and sleeve ends away from all light, and they showed as black lumps */
  const baked = (k, o = {}) => mats['b_' + k] || (() => { const c = G.tex[k + '_c'], r = G.tex[k + '_r'], n = o.n ? G.tex[k + '_n'] : null; for (const t of [c, r, n]) if (t) t.channel = 0; r.wrapS = r.wrapT = c.wrapS = c.wrapT = THREE.ClampToEdgeWrapping; return mats['b_' + k] = G.mat(new THREE.MeshStandardMaterial({ map: c, aoMap: r, roughnessMap: r, metalnessMap: r, roughness: 1, metalness: 1, normalMap: n, color: k === 'arms' ? new THREE.Color(1.0, .86, .62) : new THREE.Color(1, 1, 1), normalScale: new THREE.Vector2(o.n || 1, o.n || 1), envMapIntensity: o.env || 1, side: k === 'arms' ? THREE.DoubleSide : THREE.FrontSide }), k === 'gun' ? gunLit : k === 'arms' ? armsLit : k === 'round' ? roundLit : doorLit); })();
  const part = (k, o) => { const m = new THREE.Mesh(G.sculpt[k], baked(k, o)); m.frustumCulled = false; return m; };

  // ---------- the door gun on its mount (origin at the pintle pivot, barrel along -Z) ----------
  // the lid of the ammunition box, thrown open: a pressed tray with a folded rim, a rubber seal, a stiffening panel and its hinge. The baked gun came with a bare sheet, which is taken out here
  const lidOff = () => { const q = G.sculpt.gun; if (q.userData.lidOff) return; q.userData.lidOff = true; const p = q.attributes.position, I = q.index.array, K = []; for (let i = 0; i < I.length; i += 3) if (!(p.getX(I[i]) < -.3 && p.getX(I[i + 1]) < -.3 && p.getX(I[i + 2]) < -.3)) K.push(I[i], I[i + 1], I[i + 2]); q.setIndex(new THREE.BufferAttribute(new I.constructor(K), 1)); };
  const lid = () => { const B = new G.Builder(), ol = '#4b5238', dk = '#3a4030', ru = '#14130f', W = .112, L = .291, box = (w, h, d, at, color, rot) => B.add(new THREE.BoxGeometry(w, h, d), { at, color, rot });
    const edge = (w, d, at) => { box(w, .0135, d, at, ol); box(w + .0012, .0022, d + .0012, [at[0], at[1] + .0072, at[2]], '#79806a'); }; // the rolled lip is where the paint wears through
    box(W, .0016, L, [W / 2, 0, 0], ol); edge(.0020, L, [W, .006, 0]); edge(.0020, L, [0, .006, 0]); edge(W, .0020, [W / 2, .006, L / 2]); edge(W, .0020, [W / 2, .006, -L / 2]);
    box(W - .020, .0030, L - .040, [W / 2, .0012, 0], '#535a3f'); box(W - .034, .0030, L - .056, [W / 2, .0022, 0], dk); // pressed panel, one step up and one down
    for (const [w, d, x, z] of [[.0060, L - .006, W - .0052, 0], [.0060, L - .006, .0052, 0], [W - .006, .0060, W / 2, L / 2 - .0052], [W - .006, .0060, W / 2, -L / 2 + .0052]]) box(w, .0036, d, [x, .0022, z], ru);
    for (const z of [-.095, 0, .095]) { B.add(new THREE.CylinderGeometry(.0034, .0034, .040, 10).rotateX(PI / 2), { at: [-.0030, .001, z], color: '#5d6352' }); box(.012, .0014, .034, [.006, -.0012, z], '#565d47'); }
    box(.0016, .026, .036, [W + .0016, -.002, 0], '#59604c'); box(.004, .004, .040, [W + .003, -.014, 0], '#8b8f86'); // the catch
    const t = G.canvas(256, 256, (c, w) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, w); for (let i = 0; i < 900; i++) { const v = Math.random(); c.globalAlpha = v * .14; c.fillStyle = Math.random() < .55 ? '#000' : '#fff7dd'; const r = Math.random() * 9; c.beginPath(); c.arc(Math.random() * w, Math.random() * w, r, 0, 7); c.fill(); } c.lineWidth = 1; for (let i = 0; i < 70; i++) { c.globalAlpha = Math.random() * .4; c.strokeStyle = Math.random() < .5 ? '#1c1a12' : '#fff'; const x = Math.random() * w, y = Math.random() * w, a = Math.random() * 7, l = Math.random() * 40; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); } });
    const m = new THREE.Mesh(B.build(), G.mat(new THREE.MeshStandardMaterial({ map: t, vertexColors: true, roughness: .58, metalness: .25 }), doorLit)); m.position.set(-.2835, -.0265, -.0185); m.rotation.z = 2.55; m.scale.y = -1; m.material.side = THREE.DoubleSide; m.frustumCulled = false; return m; };
  // the baked case head shares its normals with the rim, so it shaded as a ball: give the end its own, facing straight back
  const headsFlat = () => { const q = G.sculpt.round; if (q.userData.flat) return; const p = q.attributes.position, I = Array.from(q.index.array), n = p.count, more = new Map();
    for (let t = 0; t < I.length; t += 3) if (p.getZ(I[t]) > .0349 && p.getZ(I[t + 1]) > .0349 && p.getZ(I[t + 2]) > .0349) for (let j = t; j < t + 3; j++) { if (!more.has(I[j])) more.set(I[j], n + more.size); I[j] = more.get(I[j]); }
    const o = new THREE.BufferGeometry(); for (const k in q.attributes) { const a = q.attributes[k], s = a.itemSize, v = new Float32Array((n + more.size) * s), put = (to, from) => { for (let c = 0; c < s; c++) v[to * s + c] = c === 0 ? a.getX(from) : c === 1 ? a.getY(from) : a.getZ(from); }; for (let i = 0; i < n; i++) put(i, i); for (const [from, to] of more) { put(to, from); if (k === 'normal') v.set([0, 0, 1], to * 3); } o.setAttribute(k, new THREE.BufferAttribute(v, s)); }
    o.setIndex(I); o.computeBoundingSphere(); o.userData.flat = true; G.sculpt.round = o; };
  const bump = (t, at) => Math.exp(-(((t - at - .03) / .045) ** 2));
  G.models.m60 = () => { lidOff(); headsFlat(); const g = new THREE.Group(), q0 = G.sculpt.gun, P0 = q0.attributes.position;
    const knob = i => P0.getX(i) > .030 && P0.getX(i) < .095 && P0.getY(i) > .046 && P0.getY(i) < .068 && P0.getZ(i) > .0265 && P0.getZ(i) < .0435, mk = geo => { const m = new THREE.Mesh(geo, baked('gun', { env: 1.25 })); m.frustumCulled = false; return m; }; // the charging handle is cut loose so it can be racked
    const handle = mk(part_(q0, (t, a, b, c) => knob(a) && knob(b) && knob(c))); g.add(lid(), mk(part_(q0, (t, a, b, c) => !(knob(a) && knob(b) && knob(c)))), handle, part('arms', { n: 1.1, env: .9 }));
    const lab = G.canvas(256, 128, c => { c.fillStyle = '#c9ab3a'; c.font = '700 34px "Saira Stencil One",sans-serif'; c.fillText('220 CARTRIDGES', 8, 40); c.fillText('7.62 MM LINKED', 8, 80); c.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 420; i++) { c.globalAlpha = Math.random() * .7; c.beginPath(); c.arc(Math.random() * 256, Math.random() * 128, Math.random() * 2.6, 0, 7); c.fill(); } }), lm = new THREE.Mesh(new THREE.PlaneGeometry(.082, .041), G.mat(new THREE.MeshStandardMaterial({ map: lab, transparent: true, roughness: .7, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2 }), doorLit)); lm.position.set(-.222, -.151, .1262); g.add(lm);
    const N = 26, belt = new THREE.InstancedMesh(G.sculpt.round, baked('round', { env: 1.25 }), N); belt.frustumCulled = false; g.add(belt);
    { const X = 7, Z = 4, st = new THREE.InstancedMesh(G.sculpt.round, baked('round', { env: 1.25 }), X * Z * 2), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), at = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1); let had = -1;
      // n: rounds gone from this box. The pile sinks as they go, fast at first, and the top layer is tugged about
      g.userData.box = n => { if (n === had) return; had = n; let i = 0; const deep = .036 * (1 - Math.exp(-n / 260));
        for (let z = 0; z < Z; z++) for (let l = 0; l < 2; l++) for (let x = 0; x < X; x++) { const w = Math.sin(x * 1.1 + z * 2.3 + l * 2), j = !l && n ? Math.sin(n * 1.7 + x * 2.9 + z * 4.1) : 0, y = -.0570 - l * .0125 + w * .0032 + (z === 1 ? .004 : 0) - deep * (.7 + .3 * x / X) + j * .0022; M.compose(at.set(-.2675 + x * .0149 + (l ? .006 : 0) + j * .0012, y, -.1195 + z * .0665 + Math.sin(x * 2.7 + z) * .0016 + j * .0025), Q.setFromEuler(E.set(Math.sin(x + z * 1.7) * .05 + j * .09, Math.sin(x * 1.9 + z) * .03 + j * .04, w * .3)), one); st.setMatrixAt(i++, M); } st.instanceMatrix.needsUpdate = true; };
      g.userData.box(0); st.frustumCulled = false; g.add(st); }
    const curve = new THREE.CatmullRomCurve3([[-.012, .0815], [-.040, .0828], [-.072, .0905], [-.112, .1050], [-.150, .0890], [-.176, .0500], [-.190, -.0050], [-.200, -.0620], [-.212, -.1000]].map(p => new THREE.Vector3(p[0], p[1], -.022))), len = curve.getLength(), mt = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), zz = new THREE.Vector3(0, 0, 1), yy = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
    g.userData.belt = (phase, wob) => { for (let i = 0; i < N; i++) { const t = clamp((i + 1 - phase % 1) * .0146 / len), p = curve.getPointAt(t), tn = curve.getTangentAt(t), id = Math.floor(phase) + i; const w = Math.sin(t * PI) * wob; p.y += w * Math.sin(i * 1.3 + phase * 6) * .007; p.z += Math.sin(id * 2.7) * .0012 + w * .006 * Math.sin(i * .8 + phase * 4); q.setFromAxisAngle(zz, Math.atan2(-tn.y, -tn.x)); q2.setFromAxisAngle(yy, Math.sin(id * 1.9) * .025); q.multiply(q2); mt.compose(p, q, one); belt.setMatrixAt(i, mt); } belt.instanceMatrix.needsUpdate = true; };
    g.userData.belt(0, 0); // working the gun. t: seconds since it jammed (less than zero when it has not), time: the clock, kick: the recoil still in the gun
    // returns how the gun is held meanwhile: nose down, rolled to show the handle, jolted back, lowered
    g.userData.work = (t, time, kick) => { const on = t >= 0, far = on ? smooth(.18, .60, t) * (1 - smooth(1.62, 2.06, t)) : 0, pull = on ? smooth(.74, .98, t) - smooth(1.26, 1.48, t) : 0, hold = on ? smooth(0, .22, t) * (1 - smooth(1.78, 2.10, t)) : 0, jolt = on ? bump(t, .98) - bump(t, 1.48) : 0, k = Math.min(1.6, kick), arc = Math.sin(PI * far);
      handle.position.z = pull * .13; GUN.uReach.value.set(.008 * far + .045 * arc, .022 * far + .012 * arc, -.305 * far + pull * .13); GUN.uHands.value.set(0, Math.sin(time * 91) * .0014 * k, -.0045 * k);
      return [-.040 * hold + jolt * .014, .17 * hold, jolt * .012, .016 * hold]; };
    g.userData.muzzle = new THREE.Vector3(0, .066, -.83); g.userData.eject = new THREE.Vector3(.045, .045, -.02); return g; };

  // ---------- targets and scenery that breaks ----------
  const pmat = G.propMat = () => mats.prop || (mats.prop = G.mat(new THREE.MeshLambertMaterial({ map: G.tex.props_c, side: THREE.DoubleSide })));
  const prop = (k, sc, gr = new THREE.Group()) => { gr.add(mesh(G.sculpt['p_' + k], pmat())); gr.scale.setScalar(sc); return gr; };
  G.models.drums = () => prop('drums', 1.4); G.models.crates = () => prop('crates', 1.36); G.models.sampan = () => prop('boat', 1.36);
  G.models.aa = () => { const g = prop('pit', 1.42); g.add(mesh(G.sculpt.p_mount, pmat())); const gun = new THREE.Group(); gun.add(mesh(G.sculpt.p_dshk, pmat())); gun.position.y = 1.22; g.add(gun); g.userData.gun = gun; return g; };
  G.models.phantom = () => { const g = new THREE.Group(); g.add(mesh(G.sculpt.phantom, hull('phantom'))); for (const s of [-1, 1]) for (const [l, r, o] of [[4.2, .36, .35], [2.4, .24, .8]]) { const f = new THREE.Mesh(new THREE.ConeGeometry(r, l, 14, 1, true).rotateZ(PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 2.1, .7), transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); f.position.set(-6.6 - l / 2, -.14, s * 1.05); g.add(f); } g.scale.setScalar(1.15); return g; };
  let can = null; G.models.canister = () => { if (can) return mesh(can, lam(), false); const B = new G.Builder(); B.cap(.4, 2.2, { rot: [0, 0, PI / 2], color: '#c9ccc0' }, 4, 9); B.box(.5, .9, .05, { at: [-1.4, 0, 0], color: '#9ea192' }); return mesh(can = B.build(), lam(), false); };
  G.models.rocket = () => { // PG-7: fuze, ogive, back cone, thin motor tube, tail fins
    const B = new G.Builder(), o = '#4d5330', L = (pts, c) => B.add(new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(q[0], q[1])), 14), { rot: [PI / 2, 0, 0], color: c }); L([[0, .62], [.012, .61], [.014, .55], [.022, .54]], '#8d8f8c'); L([[.022, .54], [.040, .44], [.0425, .36], [.040, .30], [.022, .14], [.020, .10]], o); L([[.020, .10], [.020, -.28], [.014, -.30], [.014, -.52], [0, -.52]], '#33362a'); for (let i = 0; i < 4; i++) { const a = i * PI / 2; B.box(i % 2 ? .10 : .003, i % 2 ? .003 : .10, .07, { at: [Math.cos(a) * .05, Math.sin(a) * .05, -.47], color: '#2b2d26' }); } const g = mesh(B, lam(), false); g.scale.setScalar(1.6); return g; };
}
