// Aircraft, the door gun, and everything in the camps. Shapes and textures come from tools/bl.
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
  G.models.crewed = () => { const h = G.models.huey(), X = -.62;
    if (!bare) { const dead = new Uint8Array(G.sculpt.huey.index.count / 3); for (const [a, n] of G.crewDrop) dead.fill(1, a, a + n); bare = part_(G.sculpt.huey, t => !dead[t]); const z = G.sculpt.arms.attributes.position; hands = part_(G.sculpt.arms, (t, a, b, c) => Math.max(z.getZ(a), z.getZ(b), z.getZ(c)) < .425);
      const B = new G.Builder(), al = '#3f403a', od = '#303420', z0 = -1.59; // pintle post, its arm back to the sill, and a canvas seat on tubes
      B.cyl(.019, .019, .40, 12, { at: [X, -.53, z0], color: '#1d1e1c' }); B.cyl(.030, .030, .07, 14, { at: [X, -.715, z0], color: od }); for (const s of [-1, 1]) { B.tube([[X + s * .02, -.72, z0], [X + s * .10, -.76, -1.40], [X + s * .17, -.80, -1.17]], .016, { color: od }, 8, 8); B.rbox(.09, .012, .09, .003, { at: [X + s * .17, -.812, -1.16], color: od }); } B.tube([[X, -.56, z0], [X, -.70, -1.36], [X, -.80, -1.18]], .011, { color: od }, 8, 8);
      B.rbox(.45, .034, .44, .016, { at: [X, -.428, -.52], color: '#2c2f1d', shade: p => .75 + .4 * noise(p.x * 26, p.z * 26) }); for (const s of [-1, 1]) { B.cyl(.013, .013, .50, 10, { at: [X + s * .235, -.43, -.52], rot: [PI / 2, 0, 0], color: al }); for (const q of [-.30, -.74]) B.cyl(.012, .012, .40, 10, { at: [X + s * .235, -.63, q], color: al }); } mount = B.build();
      const ink = '#121312', aft = -1.213; // helmet cord: a straight lead, a coil that sags, and a plug in the intercom box on the bulkhead (z mirrored for the right-hand man)
      cords = [-1, 1].map(q => { const C = new G.Builder(), at = (x, y, z) => new THREE.Vector3(x, y, z * q), c = new THREE.CatmullRomCurve3([at(-.700, .340, -.700), at(-.735, .285, -.615), at(-.815, .185, -.545), at(-.95, .145, -.525), at(-1.09, .235, -.535), at(aft + .032, .385, -.54)]), pts = [], n = 620, a = new THREE.Vector3(), b = new THREE.Vector3(), t = new THREE.Vector3(), up = new THREE.Vector3(0, 0, 1);
        for (let i = 0; i <= n; i++) { const u = i / n; c.getPointAt(u, a); c.getTangentAt(u, t); b.crossVectors(t, up).normalize(); const w = .0105 * smooth(.20, .27, u) * (1 - smooth(.86, .93, u)), k = (u - .2) * 52 * PI * 2, e = new THREE.Vector3().crossVectors(t, b); pts.push([a.x + (b.x * Math.cos(k) + e.x * Math.sin(k)) * w, a.y + (b.y * Math.cos(k) + e.y * Math.sin(k)) * w, a.z + (b.z * Math.cos(k) + e.z * Math.sin(k)) * w]); }
        C.tube(pts, .0031, { color: ink }, 620, 5); C.rbox(.050, .105, .085, .006, { at: [aft + .012, .445, .54 * q], color: '#2b2d28' }); C.cyl(.010, .012, .032, 12, { at: [aft + .032, .388, .54 * q], color: '#0d0e0d' }); for (const z of [-.022, .022]) C.cyl(.010, .010, .016, 14, { at: [aft + .042, .462, .54 * q + z], rot: [0, 0, PI / 2], color: '#0c0c0c' }); return C.build(); });
      const src = G.models.m60().children.find(c => c.isInstancedMesh); rounds = src; }
    h.children[0].geometry = bare; const hm = o => { const m = hull('huey').clone(); Object.assign(m, o); return m; }; h.children[0].material = G.mat(hm({ side: THREE.DoubleSide }), cockpit(1)); { const gl = mesh(bare, G.mat(hm({ transparent: true, depthWrite: false }), cockpit(2)), false); gl.renderOrder = 3; h.add(gl); } const crew = new THREE.Group(), NECK = [X, .275, -.725]; h.add(crew); h.userData.crew = crew;
    const man = (turn, nod, gun) => { const g = new THREE.Group(), hd = new THREE.Group(), m = mesh(G.sculpt.crew_head, kit('crew_head')); g.add(mesh(G.sculpt.crew_body, kit('crew_body'))); m.position.set(-NECK[0], -NECK[1], -NECK[2]); hd.position.set(...NECK); hd.rotation.set(nod, turn, 0, 'YXZ'); hd.add(m); g.add(hd); g.userData.head = hd;
      if (gun) { const w = new THREE.Group(); w.position.set(X, 0, -1.59); const b = new THREE.InstancedMesh(G.sculpt.round, kit('round'), rounds.count); b.instanceMatrix.copy(rounds.instanceMatrix); w.add(mesh(G.sculpt.gun, kit('gun')), mesh(hands, kit('arms')), b); g.add(w, mesh(mount, lam())); } crew.add(g); return g; };
    crew.userData.left = man(0, 0, true); const r = crew.userData.right = man(-.38, -.05, true); r.rotation.y = PI; r.position.x = 2 * X;
    for (const c of cords) crew.add(mesh(c, lam()));
    for (const s of [-1, 1]) { const p = man(s * .12, .04, false); p.rotation.y = -PI / 2; p.position.set(1.66 - .80, -.02, s * .52 - X); } // nose-forward, behind their armoured seats
    return h; };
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
  // the gun: worn steel should answer the sky, so bare metal reflects more than the paint and rubber beside it
  const gunLit = s => { doorLit(s); s.fragmentShader = s.fragmentShader.replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
    {float mt=smoothstep(.25,.75,metalnessFactor);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33)))*vec3(.98,1.,1.04),.55*mt)*mix(1.25,2.5,mt);roughnessFactor=clamp(roughnessFactor*mix(1.,.80,mt),.18,1.);}`); }; gunLit.key = 'doorgun';
  // the gloves: grey leather that has gone brown with oil, darker where fingers press together, with creases at the joints and a stitched seam round each tip
  const armsLit = s => { doorLit(s); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOb=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
    varying vec3 vOb;
    float gh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float gn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+vec2(1,1)),f.x),f.y);}`).replace('#include <map_fragment>', `#include <map_fragment>
    {float ax=abs(vOb.x),w=gn(vOb.xy*160.),leath=smoothstep(-.004,.006,(diffuseColor.r-diffuseColor.g)+.002);float fz=smoothstep(.405,.392,vOb.z)*smoothstep(.108,.094,ax)*step(vOb.y,.098);
      float g=1.;g*=1.-.62*exp(-pow((vOb.y-.0108)/.0021,2.));g*=1.-.62*exp(-pow((vOb.y-.0346)/.0021,2.));g*=1.-.62*exp(-pow((vOb.y-.0574)/.0024,2.));
      float cr=0.;for(int i=0;i<3;i++){float c=.0665+float(i)*.0046+(w-.5)*.0030+.0016*sin(vOb.y*260.);cr+=exp(-pow((ax-c)/.00055,2.))*(.7-.2*float(i))*smoothstep(.25,.6,gn(vec2(vOb.y*420.,float(i)*7.)));}
      float sx=.0535+(w-.5)*.0010,sm=exp(-pow((ax-sx)/.00065,2.)),st=smoothstep(.2,.5,abs(fract(vOb.y*520.)-.5)*2.);
      vec3 c=diffuseColor.rgb;float l=dot(c,vec3(.33));c=mix(c,l*vec3(1.05,1.01,.90),leath*.55);c*=mix(.80,1.18,gn(vOb.xy*70.+vOb.z*90.))*mix(1.,mix(.86,1.12,gn(vOb.xy*900.)),.6);
      c=mix(c,c*g*(1.-.55*min(cr,1.))*(1.-.50*sm)+l*vec3(.55,.50,.40)*sm*st*.55,fz);diffuseColor.rgb=c;}`); }; armsLit.key = 'doorarms';
  const baked = (k, o = {}) => mats['b_' + k] || (() => { const c = G.tex[k + '_c'], r = G.tex[k + '_r'], n = o.n ? G.tex[k + '_n'] : null; for (const t of [c, r, n]) if (t) t.channel = 0; r.wrapS = r.wrapT = c.wrapS = c.wrapT = THREE.ClampToEdgeWrapping; return mats['b_' + k] = G.mat(new THREE.MeshStandardMaterial({ map: c, aoMap: r, roughnessMap: r, metalnessMap: r, roughness: 1, metalness: 1, normalMap: n, color: k === 'arms' ? new THREE.Color(1.0, .86, .62) : new THREE.Color(1, 1, 1), normalScale: new THREE.Vector2(o.n || 1, o.n || 1), envMapIntensity: o.env || 1, side: k === 'arms' ? THREE.DoubleSide : THREE.FrontSide }), k === 'gun' ? gunLit : k === 'arms' ? armsLit : doorLit); })();
  const part = (k, o) => { const m = new THREE.Mesh(G.sculpt[k], baked(k, o)); m.frustumCulled = false; return m; };
  G.models.cabin = () => { const g = new THREE.Group(); g.add(part('cabin'));
    const rotor = G.models.blades(7.2, .36, .42);  rotor.position.set(-.3, 1.75, 1.2); g.add(rotor); g.userData.rotor = rotor; return g; };

  // ---------- the door gun on its mount (origin at the pintle pivot, barrel along -Z) ----------
  G.models.m60 = () => { const g = new THREE.Group(); g.add(part('gun', { env: 1.25 }), part('arms', { n: 1.1, env: .9 }));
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
  let can = null; G.models.canister = () => { if (can) return mesh(can, lam(), false); const B = new G.Builder(); B.cap(.4, 2.2, { rot: [0, 0, PI / 2], color: '#c9ccc0' }, 4, 9); B.box(.5, .9, .05, { at: [-1.4, 0, 0], color: '#9ea192' }); return mesh(can = B.build(), lam(), false); };
  G.models.rocket = () => { // PG-7: fuze, ogive, back cone, thin motor tube, tail fins
    const B = new G.Builder(), o = '#4d5330', L = (pts, c) => B.add(new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(q[0], q[1])), 14), { rot: [PI / 2, 0, 0], color: c }); L([[0, .62], [.012, .61], [.014, .55], [.022, .54]], '#8d8f8c'); L([[.022, .54], [.040, .44], [.0425, .36], [.040, .30], [.022, .14], [.020, .10]], o); L([[.020, .10], [.020, -.28], [.014, -.30], [.014, -.52], [0, -.52]], '#33362a'); for (let i = 0; i < 4; i++) { const a = i * PI / 2; B.box(i % 2 ? .10 : .003, i % 2 ? .003 : .10, .07, { at: [Math.cos(a) * .05, Math.sin(a) * .05, -.47], color: '#2b2d26' }); } const g = mesh(B, lam(), false); g.scale.setScalar(1.6); return g; };
}
