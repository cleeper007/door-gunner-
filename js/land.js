// The valley: baked height and field maps, terrain, river and paddy water with mirror reflections.
{
  const { clamp, lerp, smooth, fbm, noise } = G;
  const river = G.river = z => 46 * Math.sin(z * .0095) + 22 * Math.sin(z * .021 + 1.3);
  G.camps = [{ x: 86, z: 14, a: .4 }, { x: -72, z: -20, a: 2.2 }, { x: -26, z: 152, a: 4 }, { x: 18, z: -168, a: 1.2 }];
  const N = 1024, S = 512, ON = 512, OS = 4800; let HI, HO, JU, ED, PL, DI;
  // plot kinds, from the baked map: 0 mirror water, 1 seedlings in water, 2 green rice, 3 ripe rice, 4 fallow mud, -1 not a paddy
  const at = (a, n, s, x, z) => { const u = clamp((x / s + .5) * n - .5, 0, n - 1.001), v = clamp((z / s + .5) * n - .5, 0, n - 1.001), i = u | 0, j = v | 0, p = u - i, q = v - j, k = j * n + i; return (a[k] * (1 - p) + a[k + 1] * p) * (1 - q) + (a[k + n] * (1 - p) + a[k + n + 1] * p) * q; };
  const inside = (x, z) => Math.abs(x) < 255 && Math.abs(z) < 255;
  G.h = (x, z) => inside(x, z) ? at(HI, N, S, x, z) : at(HO, ON, OS, x, z);
  G.jungle = (x, z) => inside(x, z) ? at(JU, N, S, x, z) : 1;
  G.plot = (x, z) => { if (!inside(x, z)) return null; const k = ((z / S + .5) * N | 0) * N + ((x / S + .5) * N | 0), c = PL[k]; return c < 30 ? null : { kind: Math.min(4, (c - 40) / 40 | 0), rnd: ((c - 40) % 40) / 24, edge: ED[k] / 255 * 4 }; };
  G.dirt = (x, z) => inside(x, z) ? at(DI, N, S, x, z) / 255 : 0;
  G.wetAt = (x, z) => { const p = G.plot(x, z); return G.h(x, z) < .1 || !!p && p.kind < 2 && p.edge > .9; };
  G.isOpen = (x, z) => G.h(x, z) > .7 && Math.hypot(x, z) < 225;

  const pixels = async name => { const b = await createImageBitmap(G.blobs[name], { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const k = c.getContext('2d', { willReadFrequently: true }); k.drawImage(b, 0, 0); return k.getImageData(0, 0, b.width, b.height); };
  G.pixels = pixels;
  G.prepLand = async () => {
    const [h, f, o] = await Promise.all(['land_h', 'land_f', 'land_o'].map(pixels)), n = N * N; HI = new Float32Array(n); JU = new Float32Array(n); ED = new Uint8Array(n); PL = new Uint8Array(n); DI = new Uint8Array(n); HO = new Float32Array(ON * ON);
    for (let i = 0; i < n; i++) { HI[i] = (h.data[i * 4] * 256 + h.data[i * 4 + 1]) / 65535 * 80 - 8; JU[i] = h.data[i * 4 + 2] / 255; ED[i] = f.data[i * 4]; PL[i] = f.data[i * 4 + 1]; DI[i] = f.data[i * 4 + 2]; }
    for (let i = 0; i < ON * ON; i++) HO[i] = (o.data[i * 4] * 256 + o.data[i * 4 + 1]) / 65535 * 600 - 8;
    // ground textures go into two array textures: colour (alpha = occlusion) and normal
    const names = ['grass', 'litter', 'mud', 'dirt', 'rice'], C = [], M = []; for (const k of names) { C.push((await pixels('gr_' + k + '_c')).data); M.push((await pixels('gr_' + k + '_n')).data); }
    const w = Math.round(Math.sqrt(C[0].length / 4)), pack = (L, srgb) => { const d = new Uint8Array(w * w * 4 * L.length); L.forEach((a, i) => d.set(a, i * w * w * 4)); const t = new THREE.DataArrayTexture(d, w, w, L.length); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    G.gndC = pack(C, true); G.gndN = pack(M, false);
  };

  // broad ground colour, baked once; grass and rice read it so tufts always match the soil or crop around them
  G.bakeTint = r => { const U = G.U, rt = new THREE.WebGLRenderTarget(512, 512, { depthBuffer: false, type: THREE.HalfFloatType }), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { uLand: U.uLand, uPlot: U.uPlot, uGC: U.uGC }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `varying vec2 u;uniform sampler2D uLand,uPlot;uniform mediump sampler2DArray uGC;${G.NOISE}vec3 av(float i){return textureLod(uGC,vec3(.5,.5,i),9.).rgb;}
    void main(){vec2 q=(u-.5)*512.;vec4 L=texture2D(uLand,u);float mac=fb(q*.031),mid=fb(q*.13+7.),dry=smoothstep(.42,.68,mac*.7+mid*.3);vec3 cg=av(0.)*mix(vec3(.86,.98,.8),vec3(1.62,1.24,.98),dry)*(.72+.56*mid);
      cg=mix(cg,av(1.)*vec3(.8,.95,.62),smoothstep(.35,.8,L.a)*.5);float wm=smoothstep(1.5,.4,L.r);cg=mix(cg,av(0.)*vec3(.95,1.05,.7)*.85,wm*.6);
      float code=texture2D(uPlot,u).r*255.;if(code>30.&&L.g>.6){float kind=floor((code-40.)/40.),rn=fract((code-40.)/40.)*1.6;vec3 r=av(4.);if(kind<1.5)cg=r*vec3(1.05,1.15,.8);else if(kind<2.5)cg=r*mix(vec3(.8,.98,.72),vec3(1.12,1.1,.82),rn)*(.8+.4*mid);else if(kind<3.5)cg=(r*.55+dot(r,vec3(.5)))*vec3(1.28,.98,.42)*(.85+.4*mid);}
      gl_FragColor=vec4(cg,1.);}` })); m.frustumCulled = false; sc.add(m); const o = r.getRenderTarget(); r.setRenderTarget(rt); r.render(sc, cam); r.setRenderTarget(o); U.uTint = { value: rt.texture }; };

  G.buildLand = (scene, low) => {
    const U = G.U, half = THREE.DataUtils.toHalfFloat;
    { const d = new Uint16Array(N * N * 4); for (let i = 0; i < N * N; i++) { d[i * 4] = half(HI[i]); d[i * 4 + 1] = half(ED[i] / 255 * 4); d[i * 4 + 2] = half(DI[i] / 255); d[i * 4 + 3] = half(JU[i]); } const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uLand = { value: t }; }
    { const t = new THREE.DataTexture(PL, N, N, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; U.uPlot = { value: t }; }
    U.uGC = { value: G.gndC }; U.uGN = { value: G.gndN }; U.uCan = { value: null }; U.uFar = { value: null }; U.uRefl = { value: null }; U.uReflM = { value: new THREE.Matrix4() }; U.uReflOn = { value: 0 }; U.uFocus = { value: new THREE.Vector3() }; U.uWave = { value: G.tex.wave_n };

    // ---------- shared water look ----------
    const WATER = G.WATERLIB = `uniform sampler2D uRefl,uWave;uniform mat4 uReflM;uniform float uReflOn;
    vec2 rings(vec2 p,float t){vec2 s=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?1.35:2.3)+float(k)*7.3,c=floor(q),f=fract(q)-.5;float r=fract(sin(dot(c,vec2(127.1,311.7)))*43758.5),a=fract(t*(1.1+.5*r)+r*17.);vec2 o=(vec2(fract(r*91.7),fract(r*47.3))-.5)*.4;f-=o;float d=length(f),w=d-a*.30;s+=f/max(d,.01)*sin(w*70.)*exp(-w*w*900.)*(1.-a)*step(d,.3);}return s;}
    vec2 wv(vec2 p){return texture2D(uWave,p).xy*2.-1.;}
    // look the mirrored scene up along the actual reflected ray, so ripples bend it the right way and paddies at any height still line up
    vec4 mirror(vec3 P,vec3 R,float blur){vec3 sk=skyBase(R);if(uReflOn<.5){float tr=smoothstep(.015,.24,R.y+.05*sin(P.z*.21+sin(P.x*.13)*2.));return vec4(mix(sk*vec3(.17,.20,.11),sk,tr),0.);} /* no mirror pass: low rays meet the tree line, not the sky */vec4 q=uReflM*vec4(P+R*46.,1.);vec2 uv=q.xy/q.w;vec4 r=textureLod(uRefl,clamp(uv,.002,.998),blur);float in_=smoothstep(0.,.03,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)))*step(0.,q.w);return vec4(mix(sk,r.rgb,in_),r.a*in_);}`;

    // ---------- terrain mesh: an even grid on the valley floor, growing rings outside ----------
    const M = low ? 256 : 384, step = S / M, pos = [], nor = [], e = 1.2, vn = (x, z) => { const r = Math.hypot(x, z), d = r > 250 ? 9 : e, a = G.h(x + d, z) - G.h(x - d, z), b = G.h(x, z + d) - G.h(x, z - d), l = 1 / Math.hypot(a, 2 * d, b); return [-a * l, 2 * d * l, -b * l]; };
    const vert = (x, z) => { pos.push(x, G.h(x, z), z); nor.push(...vn(x, z)); };
    for (let j = 0; j <= M; j++) for (let i = 0; i <= M; i++) vert(clamp(-S / 2 + i * step, -255.4, 255.4), clamp(-S / 2 + j * step, -255.4, 255.4));
    const ringStart = pos.length / 3, per = M * 4, edge = []; for (let i = 0; i < M; i++) edge.push([i, 0]); for (let i = 0; i < M; i++) edge.push([M, i]); for (let i = M; i > 0; i--) edge.push([i, M]); for (let i = M; i > 0; i--) edge.push([0, i]);
    const rings = []; for (let r = 255.4, d = step * 1.3; r < 2350; d *= low ? 1.16 : 1.1) { r += d; rings.push(r); } for (const r of rings) for (const [i, j] of edge) { const x = -1 + 2 * i / M, z = -1 + 2 * j / M, l = Math.hypot(x, z), k = lerp(1, 1 / l, smooth(260, 900, r)); vert(x * r * k, z * r * k); }
    const P = new THREE.Float32BufferAttribute(pos, 3), NN = new THREE.Float32BufferAttribute(nor, 3), idx = [];
    const chunk = (list) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', P); g.setAttribute('normal', NN); g.setIndex(list); const b = new THREE.Box3(), v = new THREE.Vector3(); for (const i of list) b.expandByPoint(v.fromBufferAttribute(P, i)); g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); return g; };
    const CN = 6, cs = M / CN | 0; for (let cj = 0; cj < CN; cj++) for (let ci = 0; ci < CN; ci++) { const l = []; for (let j = cj * cs; j < (cj === CN - 1 ? M : (cj + 1) * cs); j++) for (let i = ci * cs; i < (ci === CN - 1 ? M : (ci + 1) * cs); i++) { const a = j * (M + 1) + i, b = a + 1, c = a + M + 1, d = c + 1; l.push(a, c, b, b, c, d); } idx.push(l); }
    const ringI = (r, k) => r < 0 ? edge[k % per][1] * (M + 1) + edge[k % per][0] : ringStart + r * per + k % per; for (let q = 0; q < 8; q++) { const l = []; for (let r = -1; r < rings.length - 1; r++) for (let k = q * per / 8; k < (q + 1) * per / 8; k++) { const a = ringI(r, k), b = ringI(r, k + 1), c = ringI(r + 1, k), d = ringI(r + 1, k + 1); l.push(a, b, c, b, d, c); } idx.push(l); }

    const mat = G.mat(new THREE.MeshLambertMaterial({}), function landHook(s) {
      for (const k of ['uLand', 'uPlot', 'uGC', 'uGN', 'uCan', 'uFar', 'uRefl', 'uReflM', 'uReflOn', 'uFocus', 'uWave', 'uGlow', 'uFlash', 'uSunL', 'uAmbL']) s.uniforms[k] = U[k];
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW,vNw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;vNw=normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW,vNw;uniform sampler2D uLand,uPlot,uCan,uFar;uniform mediump sampler2DArray uGC,uGN;uniform float uRain,uFlash,uGlow;uniform vec3 uFocus,uSunL,uAmbL;
        vec3 gNw;float gWet,gOcc,gFarS;${G.NOISE}`).replace('#include <fog_pars_fragment>', `#include <fog_pars_fragment>\n${G.SKYFN}${WATER}${G.FLARELIB}
        // each layer is sampled twice at different turns and sizes so the tile never shows
        vec4 lay(float i,vec2 q,float s,float k,out vec2 n){vec2 a=q/s,b=mat2(.809,.588,-.588,.809)*q/(s*1.73)+.37;vec4 A=texture(uGC,vec3(a,i)),B=texture(uGC,vec3(b,i));vec2 na=texture(uGN,vec3(a,i)).xy*2.-1.,nb=mat2(.809,-.588,.588,.809)*(texture(uGN,vec3(b,i)).xy*2.-1.);float m=smoothstep(.35,.65,k+(A.a-B.a)*.5);n=mix(na,nb,m);return mix(A,B,m);}`)
        .replace('#include <color_fragment>', `{
        vec2 q=vW.xz,uv=q/${S}.+.5;bool in_=max(abs(q.x),abs(q.y))<255.;vec4 L=in_?texture2D(uLand,uv):vec4(vW.y,0.,0.,1.);float dist=length(vFogV);
        float mac=fb(q*.031),mic=vn(q*.37),mid=fb(q*.13+7.);
        // relief straight from the height map, so banks and bunds stay crisp
        gNw=normalize(vNw);if(in_){float e=.5/${S}.;float hx=texture2D(uLand,uv+vec2(e,0.)).r-texture2D(uLand,uv-vec2(e,0.)).r,hz=texture2D(uLand,uv+vec2(0.,e)).r-texture2D(uLand,uv-vec2(0.,e)).r;gNw=normalize(mix(gNw,normalize(vec3(-hx,.5,-hz)),smoothstep(190.,60.,dist)*.9));}
        vec2 nG,nL,nM,nD,nR;vec4 g=lay(0.,q,5.,mic,nG),l=lay(1.,q,4.6,mic,nL),m=lay(2.,q,7.,mic,nM),d=lay(3.,q,6.5,mic,nD);
        float dry=smoothstep(.42,.68,mac*.7+mid*.3);vec3 cg=g.rgb*mix(vec3(.86,.98,.8),vec3(1.62,1.24,.98),dry)*(.72+.56*mid);
        vec3 cl=l.rgb*mix(vec3(.62,.72,.5),vec3(.95,.95,.8),mid),cm=m.rgb*mix(vec3(.85),vec3(1.12,1.06,.95),mid),cd=d.rgb*(.62+.5*mid)*vec3(.92,.86,.82);
        float steep=1.-gNw.y;float wj=smoothstep(.25,.7,L.a+(mid-.5)*.5);
        float wd=smoothstep(.28,.72,L.b+(mid-.5)*.7)*smoothstep(.0,.2,L.b);
        float wm=max(smoothstep(1.7,.5,vW.y+(mid-.5)*1.2),smoothstep(.16,.34,steep)*step(vW.y,4.));if(!in_)wm=smoothstep(1.4,.3,vW.y);
        vec4 w=vec4(1.,wj*1.6,wm*2.4,wd*2.2);w*=vec4(.3+g.a,.3+l.a,.3+m.a,.4+d.a);w.x*=(1.-wj*.8)*(1.-wm)*(1.-wd);w=max(w-max(max(w.x,w.y),max(w.z,w.w))*.45,0.);w/=w.x+w.y+w.z+w.w;
        { // open ground: tussocks, straw and worn earth, so it never reads as lawn from the air
          float tu=vn(q*.85+3.)*.5+vn(q*2.1)*.32+vn(q*5.3)*.18,pt=fb(q*.055+20.);cg*=mix(.52,1.32,smoothstep(.30,.68,tu));cg=mix(cg,dot(cg,vec3(.4))*vec3(1.45,1.12,.55),smoothstep(.46,.70,pt+(tu-.5)*.5)*.55);cg=mix(cg,cd*.85,smoothstep(.60,.74,vn(q*.33+40.)*.7+tu*.4)*.55);}
        vec3 c=cg*w.x+cl*w.y+cm*w.z+cd*w.w;vec2 nn=nG*w.x*.8+nL*w.y+nM*w.z*1.2+nD*w.w*1.2;gWet=0.;
        // damp and darker toward the waterline
        c*=mix(1.,.5,smoothstep(.75,.02,vW.y));gWet=smoothstep(.45,.0,vW.y)*.6;
        // cut banks: rain grooves down the face, bedding bands, a dark undercut below the turf
        {float bank=smoothstep(.10,.30,steep)*step(vW.y,6.);if(bank>.01){vec4 k1=lay(2.,vec2(q.x+q.y,vW.y*2.2+q.x*.3),5.,mic,nM);float gv=fb(vec2(q.x*.9+q.y*.35,q.y*.9-q.x*.35)),gf=vn(q*3.1),bd=vn(vec2(vW.y*4.+mid*3.,mac*6.));
          vec3 clay=mix(vec3(.088,.056,.031),vec3(.205,.137,.080),gv*.75+bd*.25)*(.62+.5*gf)*(.55+1.1*k1.a);float turf=smoothstep(.45,.75,vn(q*1.1+9.)*.6+mid*.5+(vW.y-1.5)*.35-.1);clay=mix(clay,cg*.8,turf*.75);c=mix(c,clay,bank*.85);nn+=nM*bank*.9;}}
        c*=mix(1.,.55,smoothstep(.55,.04,vW.y)*step(vW.y,1.));
        // paddies
        float code=in_?texture2D(uPlot,uv).r*255.:0.;if(code>30.&&L.g>.35){float kind=floor((code-40.)/40.),rn=fract((code-40.)/40.)*1.6;float ed=L.g+(mic-.5)*.25,inn=smoothstep(.72,1.0,ed);
          vec3 fc;vec2 fn;vec4 r=lay(4.,q,4.,mic,nR);
          if(kind<1.5){float mudl=smoothstep(.55,.75,fb(q*.21+rn*40.));mudl*=1.-.8*step(.5,uRain);vec3 silt=mix(vec3(.088,.074,.046),vec3(.120,.094,.058),fb(q*.13+rn*20.));fc=mix(mix(silt,cm*.62,.22),cm*vec3(1.05,.92,.74)*.9,mudl);fn=nM*.3*mudl;gWet=max(gWet,inn*(1.-mudl*.55*step(.5,rn)));if(kind>.5)fc=mix(fc,r.rgb*1.1,.22*smoothstep(60.,170.,dist));}
          else if(kind<2.5){fc=r.rgb*mix(vec3(.8,.98,.72),vec3(1.12,1.1,.82),rn)*(.8+.4*mid);fn=nR;}
          else if(kind<3.5){fc=(r.rgb*.55+dot(r.rgb,vec3(.5)))*vec3(1.28,.98,.42)*(.85+.4*mid);fn=nR;}
          else{fc=mix(cm*vec3(1.15,1.05,.95),cg*vec3(1.3,1.05,.8),smoothstep(.45,.62,mid)*.7);fn=nM;}
          c=mix(c,fc,inn);nn=mix(nn,fn,inn);}
        gWet=max(gWet,uRain*.75*(w.z+w.w*.8)*smoothstep(.62,.35,mid));gWet*=1.-smoothstep(.06,.22,steep);
        // the hills: canopy colour shows between the trees
        float hill=smoothstep(215.,300.,length(q));c=mix(c,vec3(.022,.034,.011)*(.6+.8*mid),hill*wj*.92);
        nn*=smoothstep(230.,40.,dist)*.9;gNw=normalize(gNw+vec3(nn.x,0.,-nn.y)*(1.-gWet));
        vec4 cn=in_?texture2D(uCan,uv):vec4(0.);gOcc=1.-.62*cn.r;gFarS=in_?mix(1.,texture2D(uFar,uv).r,smoothstep(88.,106.,max(abs(q.x-uFocus.x),abs(q.y-uFocus.z)))):mix(.5,1.,hill*0.+.5);
        diffuseColor.rgb=c;}`).replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gNw,0.)).xyz);')
        .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\nreflectedLight.directDiffuse*=gFarS;').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse*=gOcc;')
        .replace('#include <opaque_fragment>', `if(gWet>.01){vec3 V=-normalize((vec4(vFogV,0.)*viewMatrix).xyz);vec2 p=vW.xz;float br=smoothstep(.35,.7,vn(p*.04+uTime*.05));vec2 rp=(wv(p*.21+uTime*vec2(.012,.02))*.6+wv(p*.53-uTime*vec2(.02,.013))*.4)*(.005+.016*br+uRain*.03);vec2 rq=vec2(0.);if(uRain>.5){rq=rings(p,uTime);rp+=rq*.40*smoothstep(95.,25.,length(vFogV));}
          vec3 n=normalize(vec3(rp.x,1.,rp.y)+(gNw-vec3(0.,1.,0.))*.25);vec3 R=reflect(-V,n);R.y=abs(R.y)+.004;R=normalize(R);float F=.02+.98*pow(1.-max(dot(n,V),0.),5.);
          vec4 rf=mirror(vW,R,1.+br*1.5);float s=max(dot(R,uSun),0.);vec3 sp=uSunCol*(pow(s,900.)*14.+pow(s,90.)*.5)*uGlow*(1.-rf.a)*gFarS;
          sp+=flareGlint(vW,R,260.);vec3 body=outgoingLight*.55;outgoingLight=mix(outgoingLight,mix(body,rf.rgb,clamp(F*1.25+.13,0.,1.)*(1.-.25*step(.5,uRain)))+sp+uAmbL*rq.x*.16*smoothstep(110.,30.,length(vFogV)),gWet);}\n#include <opaque_fragment>`);
    });
    idx.forEach((l, i) => { const m = new THREE.Mesh(chunk(l), mat); m.receiveShadow = i < CN * CN; m.layers.enable(2); m.matrixAutoUpdate = false; scene.add(m); });

    // ---------- river ----------
    const wm = new THREE.ShaderMaterial({
      uniforms: U, vertexShader: 'varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader: `varying vec3 vW;uniform float uTime,uAmb,uRain,uFlash,uGlow;uniform vec3 uWater,uSunL,uAmbL,uSun,uSunCol;uniform sampler2D uLand,uFar,uCan;${G.NOISE}${G.FOGLIB}${G.SKYFN}${WATER}${G.FLARELIB}
      void main(){vec3 V=cameraPosition-vW;float d=length(V);V/=d;vec2 q=vW.xz,uv=q/${S}.+.5;bool in_=max(abs(q.x),abs(q.y))<255.;vec4 L=in_?texture2D(uLand,uv):vec4(-2.4,0.,0.,0.);float dep=max(-L.r,0.);
        // current runs along the bends; ripples ride on it, broken up by slick patches
        float dx=46.*.0095*cos(q.y*.0095)+22.*.021*cos(q.y*.021+1.3);vec2 fl=normalize(vec2(dx,1.)),sd=vec2(fl.y,-fl.x);float rx=q.x-(46.*sin(q.y*.0095)+22.*sin(q.y*.021+1.3));vec2 f=vec2(rx*.96,q.y*1.12);
        float t=uTime;float sl=fb(vec2(rx*.05,q.y*.016-t*.02)+3.),sl2=fb(vec2(rx*.16,q.y*.045-t*.05)+9.);float ru=smoothstep(.36,.66,sl*.65+sl2*.35);
        vec2 n1=wv(f*.052+vec2(.0,-t*.020)),n2=wv(f.yx*.131+vec2(t*.031,-t*.012)),n3=wv(f*.33+vec2(t*.05,-t*.07)),n4=wv(f.yx*.74-vec2(t*.09,t*.04));
        float far=1./(1.+d*.006);vec2 g=n1*.055*(.4+ru)+n2*.075*(.3+ru)+(n3*.085+n4*.06*(1.+uRain*2.))*(.18+ru)*far*mix(1.,.38,smoothstep(.3,.85,V.y));g*=(.55+uRain*.5)*mix(.5,1.,smoothstep(.0,.7,dep));vec2 rn=vec2(0.);if(uRain>.5){rn=rings(q,t);g+=rn*.42*smoothstep(95.,25.,d);}
        vec3 n=normalize(vec3(g.x*sd.x+g.y*fl.x,1.,g.x*sd.y+g.y*fl.y));vec3 R=reflect(-V,n);R.y=abs(R.y)+.006;R=normalize(R);float c1=max(dot(n,V),0.);float F=.02+.98*pow(1.-c1,5.);F=mix(F,F*.8+.02,ru*far);
        vec4 rf=mirror(vW,R,.6+ru*2.2);float far_=in_?texture2D(uFar,uv).r:1.;vec4 cn=in_?texture2D(uCan,uv):vec4(0.);
        vec3 lt=uAmbL*1.25*(1.-.55*cn.r)+uSunL*max(uSun.y,.12)*1.15*mix(.45,1.,far_);
        vec3 silt=uWater*mix(.74,.78,smoothstep(.2,2.4,dep))*(.74+.42*sl2+.12*n1.x+.07*(fb(q*.35+vec2(0.,-t*.05))-.5));vec2 ws=(n1*.7+n2*.45+n3*.15);silt*=clamp(1.-dot(ws,normalize(uSun.xz+1e-3))*(.12+.22*ru),.6,1.5);vec3 bed=vec3(.075,.052,.031)*(.6+.8*vn(q*1.7));vec3 body=mix(bed,silt,1.-exp(-dep*3.2))*lt;
        float s=max(dot(R,uSun),0.);vec3 sp=uSunCol*(pow(s,700.)*16.+pow(s,60.)*.55)*uGlow*(1.-rf.a)*far_;
        body+=mix(bed,silt,1.-exp(-dep*3.2))*flareAt(vW,vec3(0.,1.,0.),0.);sp+=flareGlint(vW,R,420.);vec3 c=mix(body,rf.rgb,clamp(F*1.12+.10,0.,1.))+sp;
        // scum lines that drift with the current, and a thin lapping edge
        float st=vn(vec2(rx*1.4+n1.x*.7,q.y*.11-t*.055))*vn(vec2(rx*.35+3.,q.y*.05-t*.05));float fm=smoothstep(.52,.72,st)*(.4+.6*vn(q*4.));float lap=smoothstep(.10,.02,dep+(vn(q*1.1+t*.4)-.5)*.10)*smoothstep(.45,.75,vn(q*3.1-t*.25));c=mix(c,vec3(.5,.45,.34)*lt,min(.5,(fm*.05+lap*.13))*smoothstep(260.,60.,d));
        if(uRain>.5)c+=uAmbL*rn.x*.16*smoothstep(110.,30.,d);gl_FragColor=vec4(airFog(c,-V,d),1.);}`
    });
    const wg = new THREE.PlaneGeometry(700, 4600, 1, 24).rotateX(-Math.PI / 2), rm = new THREE.Mesh(wg, wm); rm.frustumCulled = false; scene.add(rm); G.riverMesh = rm;

    // ---------- mirror pass: the scene flipped about the water, drawn small, only what matters at a distance ----------
    const rt = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, samples: 0 }), vc = new THREE.PerspectiveCamera(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), rq = new THREE.Matrix4(), pl = new THREE.Plane(), cp = new THREE.Vector4(), qv = new THREE.Vector4();
    vc.layers.set(2); U.uRefl.value = rt.texture; G.reflect = { on: !low, rt, size: (w, h) => { U.uReflOn.value = 0; rt.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); } }; U.uReflPass = { value: 0 };
    // the mirror takes turns with the shadow map, so no single frame pays for both; a cut or a fast turn redraws it at once
    const lastP = new THREE.Vector3(1e9, 0, 0), lastD = new THREE.Vector3(), nowD = new THREE.Vector3(); let lastF = 0;
    G.preRender = (r, sc, cam) => { if (!G.reflect.on) { U.uReflOn.value = 0; return; } cam.updateWorldMatrix(true, false); a.setFromMatrixPosition(cam.matrixWorld); if (a.y < .5) { U.uReflOn.value = 0; return; } rq.extractRotation(cam.matrixWorld); nowD.set(0, 0, -1).applyMatrix4(rq);
      if (r.shadowMap.needsUpdate && U.uReflOn.value > .5 && a.distanceToSquared(lastP) < 9 && nowD.dot(lastD) > .9988 && Math.abs(cam.fov - lastF) < 2) return; lastP.copy(a); lastD.copy(nowD); lastF = cam.fov; b.copy(nowD).add(a); c.set(0, 1, 0).applyMatrix4(rq);
      vc.position.set(a.x, -a.y, a.z); vc.up.set(c.x, -c.y, c.z); vc.lookAt(b.x, -b.y, b.z); vc.near = cam.near; vc.far = cam.far; vc.updateMatrixWorld(); vc.projectionMatrix.copy(cam.projectionMatrix); vc.projectionMatrix.elements[0] *= .9; vc.projectionMatrix.elements[5] *= .94; // a little wider than the view, so ripples at the edge still find something to reflect
      U.uReflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse);
      pl.setFromNormalAndCoplanarPoint(c.set(0, 1, 0), b.set(0, -.3, 0)).applyMatrix4(vc.matrixWorldInverse); cp.set(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant); const m = vc.projectionMatrix.elements; qv.set((Math.sign(cp.x) + m[8]) / m[0], (Math.sign(cp.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]); cp.multiplyScalar(2 / cp.dot(qv)); m[2] = cp.x; m[6] = cp.y; m[10] = cp.z + 1; m[14] = cp.w; vc.projectionMatrixInverse.copy(vc.projectionMatrix).invert();
      const au = r.shadowMap.needsUpdate; r.shadowMap.needsUpdate = false; U.uReflPass.value = 1; U.uRefl.value = null; const o = r.getRenderTarget(); r.setRenderTarget(rt); r.clear(); r.render(sc, vc); r.setRenderTarget(o); U.uReflPass.value = 0; U.uRefl.value = rt.texture; U.uReflOn.value = 1; r.shadowMap.needsUpdate = au; };

    // ---------- canopy map: how much sky the ground loses, and how high the trees stand ----------
    const CNn = 512, top = new Float32Array(CNn * CNn), occ = new Float32Array(CNn * CNn);
    G.stamp = (x, z, rad, y, k = 1) => { const r = rad / S * CNn, ci = (x / S + .5) * CNn, cj = (z / S + .5) * CNn, R = r * 1.5; for (let j = Math.max(0, cj - R | 0); j <= Math.min(CNn - 1, cj + R); j++) for (let i = Math.max(0, ci - R | 0); i <= Math.min(CNn - 1, ci + R); i++) { const d = Math.hypot(i + .5 - ci, j + .5 - cj) / r, m = j * CNn + i; if (d < 1) top[m] = Math.max(top[m], y * (1 - .3 * d * d)); occ[m] = 1 - (1 - occ[m]) * (1 - k * .72 * smooth(1.5, .2, d)); } };
    G.cover = (x, z) => { const i = (x / S + .5) * CNn | 0, j = (z / S + .5) * CNn | 0; return i < 0 || j < 0 || i >= CNn || j >= CNn ? 1 : occ[j * CNn + i]; };
    G.finishCanopy = renderer => { const d = new Uint8Array(CNn * CNn * 4); for (let i = 0; i < CNn * CNn; i++) { d[i * 4] = occ[i] * 255; d[i * 4 + 1] = clamp((top[i] + 4) / 60) * 255; d[i * 4 + 3] = 255; } const t = new THREE.DataTexture(d, CNn, CNn, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uCan.value = t;
      // long soft shadows beyond the shadow map: march the canopy toward the sun once per mission
      const frt = new THREE.WebGLRenderTarget(low ? 512 : 1024, low ? 512 : 1024, { depthBuffer: false }), sh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { uLand: U.uLand, uCan: U.uCan, uL: { value: new THREE.Vector3() } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D uLand,uCan;uniform vec3 uL;float hs(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}void main(){float h=texture2D(uLand,u).r+.4,s=0.;for(int k=0;k<5;k++){vec3 l=normalize(uL+vec3(float(k)-2.,0.,2.-float(k))*.018);float v=1.;for(int i=1;i<70;i++){float t=float(i)*(.7+.02*float(i));vec2 p=u+l.xz*t/${S}.;float y=h+l.y*t;vec4 c=texture2D(uCan,p);float tp=c.g*60.-4.;v=min(v,1.-smoothstep(-.8,1.4,tp-y)*.94);if(y>42.)break;}s+=v;}gl_FragColor=vec4(s/5.);}` }));
      const sc2 = new THREE.Scene(), oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); sh.frustumCulled = false; sc2.add(sh); U.uFar.value = frt.texture;
      G.bakeFar = r => { sh.material.uniforms.uL.value.copy(G.lightDir); const o = r.getRenderTarget(); r.setRenderTarget(frt); r.render(sc2, oc); r.setRenderTarget(o); }; };
  };
}
