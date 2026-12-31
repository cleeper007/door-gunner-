// The valley: sky, light, fog, terrain, river, paddies, jungle, camps, mountains.
{
  const { clamp, lerp, smooth, fbm, noise } = G, C = h => new THREE.Color(h);
  let R = G.seeded(1968); const rr = (a, b) => a + R() * (b - a);

  // ---------- shared uniforms and lighting moods ----------
  const U = G.U = {
    uTime: { value: 0 }, uSun: { value: new THREE.Vector3(0, .2, -1) }, uTop: { value: C(0) }, uMid: { value: C(0) }, uHor: { value: C(0) },
    uSky: { value: null }, uSkyK: { value: new THREE.Vector3(1, 1, 1) }, uSunCol: { value: C(0) }, uGlow: { value: 1 }, uDisc: { value: .997 }, uCloud: { value: .4 }, uCloudLit: { value: C(0) }, uCloudDark: { value: C(0) }, uStars: { value: 0 },
    uFogCol: { value: C(0) }, uFogSun: { value: C(0) }, uFogDen: { value: .002 }, uAmb: { value: 1 }, uWater: { value: C(0x4a3a1e) }, uRain: { value: 0 }, uFlash: { value: 0 }, uMist: { value: 0 }, uGloom: { value: 0 }, uCSh: { value: 0 }, uSunL: { value: C(0) }, uAmbL: { value: C(0) }, uHemS: { value: C(0) }, uHemG: { value: C(0) }, uReflPass: { value: 0 }, uRigInv: { value: new THREE.Matrix4() }, uFSh: { value: new THREE.Vector3() }, uSunR: { value: new THREE.Vector3(0, 1, 0) }, uFP: { value: [new THREE.Vector4(0, 78, 0, 0), new THREE.Vector4(0, 78, 0, 0), new THREE.Vector4(0, 78, 0, 0)] },
    uBurn: { value: [0, 1, 2].map(() => new THREE.Vector4(9e3, 9e3, 9e3, 9e3)) }, uBurnK: { value: [0, 0, 0] }, uAsh: { value: new THREE.Vector4(9e3, 9e3, 9e3, 9e3) }, uPits: { value: [new THREE.Vector3(9e3, 9e3, 0), new THREE.Vector3(9e3, 9e3, 0)] } /* the nests of the heavy guns: x, z, and how far round them the grass is gone */, uWind: { value: 1 }, uGust: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) } // uAsh: two houses burnt down before we came.
    // strips burnt by napalm: ends of each strip, and how far gone it is
  };
  // light levels are in the same units as the rendered skies (tools/sky/sky.c): sunL = sunlight, hemS / hemG = light from above / below
  G.moods = {
    dusk: { sky: 'dusk', skyK: [1, .97, 1.0], sun: [-.30, .125, -1], disc: .85, sunL: [2.15, 1.30, .66], hemS: [.36, .42, .53], hemG: [.15, .125, .08], ray: .22, mist: .006, csh: .35, den: .00115, glow: .55, amb: 1, water: '#6b5334', exp: 1.2, sat: .98, stars: 0, rain: 0, wind: 1 },
    haze: { sky: 'haze', skyK: [1, 1, 1], sun: [.55, .62, -.75], disc: .7, sunL: [2.35, 2.12, 1.76], hemS: [.42, .50, .63], hemG: [.15, .15, .09], ray: .12, mist: .006, csh: .5, den: .00125, glow: .4, amb: 1.05, water: '#76643f', cloud: 1, exp: 1.18, sat: .99, stars: 0, rain: 0, wind: .8 },
    monsoon: { sky: 'monsoon', skyK: [.80, .90, .95], sun: [.4, .7, -.6], disc: 0, sunL: [.26, .29, .30], hemS: [.40, .46, .49], hemG: [.10, .115, .085], ray: 0, mist: .010, csh: .15, den: .0030, glow: .08, gloom: 1, amb: .75, water: '#6a5b3c', exp: 1.26, stars: 0, rain: 1, wind: 2.5 },
    night: { sky: 'night', skyK: [.055, .085, .130], sun: [.35, .42, -.9], disc: .8, sunL: [.25, .34, .47], hemS: [.052, .074, .108], hemG: [.022, .028, .032], ray: .2, mist: .005, csh: .35, den: .0014, glow: .10, amb: .2, water: '#3b4238', exp: 1.5, sat: .62, stars: 1, rain: 0, wind: .7 },
    dawn: { sky: 'dawn', skyK: [.94, .84, .82], sun: [.42, .062, -1], disc: 1.0, sunL: [2.2, .98, .42], hemS: [.37, .37, .47], hemG: [.14, .105, .075], ray: .28, mist: .011, csh: .35, den: .0014, glow: .7, amb: .9, water: '#5f4630', exp: 1.24, sat: .98, stars: 0, rain: 0, wind: 1 }
  };

  const NOISE = `
  float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+vec2(17.1,9.2);a*=.5;}return s;}`;
  // the sky dome is a baked picture; haze takes its colour from the blurred horizon of that same picture, so far hills melt into it
  const SKYFN = 'vec3 skyBase(vec3 d){return skyTex(d,0.)+uFlash*vec3(.5,.55,.65);}';
  // haze lies low: the peaks stand up out of it and their feet are lost (airFog, below)
  const FOGLIB = G.FOGLIB = `uniform vec3 uSkyK;uniform float uFogDen,uMist,uGloom;uniform sampler2D uSky;
  float skyLod(float l){return max(0.,l+log2(float(textureSize(uSky,0).x)/6144.));} /* blur is counted from a 6144 wide sky, whatever size the picture is */
  vec3 skyTex(vec3 d,float lod){float el=degrees(asin(clamp(d.y,-.02,1.)));vec3 c=textureLod(uSky,vec2(atan(d.x,d.z)/6.2831853+1.,pow(clamp((el+1.)/91.,0.0005,1.),.588235)),skyLod(lod)).rgb;return c*c*6.*uSkyK;}
  float fgH(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float fgN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(fgH(i),fgH(i+vec2(1,0)),f.x),mix(fgH(i+vec2(0,1)),fgH(i+vec2(1,1)),f.x),f.y);}
  vec3 airFog(vec3 c,vec3 dir,float d){if(d>6.){/* our own ship is nearer: no air worth working out */ float hy=smoothstep(35.,210.,cameraPosition.y+dir.y*d),f=exp(-uFogDen*uFogDen*d*d*(1.-.66*hy));float dy=abs(dir.y)<.003?-.003:dir.y,y0=max(cameraPosition.y,0.),y1=max(y0+dy*d,0.);
    float m=uMist*6.5/abs(dy)*abs(exp(-y1/6.5)-exp(-y0/6.5));vec2 w=(cameraPosition+dir*d).xz;m*=.3+1.5*smoothstep(.3,.75,fgN(w*.015+uTime*.02)*.65+fgN(w*.047-uTime*.03)*.35);
    f*=exp(-m*smoothstep(6.,40.,d));vec3 hz=skyTex(normalize(vec3(dir.x,.035+max(dir.y,0.)*mix(.6,.22,hy),dir.z)),6.4);
    if(uGloom>0.){vec3 bh=skyTex(dir,6.);hz=mix(hz,min(hz,bh*.86),uGloom*smoothstep(120.,800.,d));} {float pk=max(hz.r,max(hz.g,hz.b));hz*=min(1.,mix(1.1,9.,smoothstep(120.,900.,d))/pk);} /* air close by is thin: it may glow when we look at a low sun through it, but not hide the trees */ /* under a dark storm the horizon is the brightest strip there is: a far ridge fades to the cloud behind it, never to something paler */
    c=mix(c,hz,(1.-f)*.98);}return c;}`;
  const CH = THREE.ShaderChunk;
  CH.fog_pars_vertex = '#ifdef USE_FOG\nvarying vec3 vFogV;\n#endif';
  CH.fog_vertex = '#ifdef USE_FOG\nvFogV = mvPosition.xyz;\n#endif';
  CH.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vFogV;uniform vec3 uSun,uSunCol;uniform float uTime,uAmb,uCSh;${FOGLIB}
  float cloudShade(){vec2 w=cameraPosition.xz+(vec4(vFogV,0.)*viewMatrix).xz;w=w*.0062+uTime*vec2(.012,.005);return 1.-uCSh*smoothstep(.42,.66,fgN(w)*.6+fgN(w*2.1+7.)*.28+fgN(w*4.7)*.12);}
  #endif`;
  CH.fog_fragment = `#ifdef USE_FOG
    {vec3 fd=normalize((vec4(vFogV,0.)*viewMatrix).xyz);gl_FragColor.rgb=airFog(gl_FragColor.rgb,fd,length(vFogV));}
  #endif`;
  CH.lights_fragment_begin = CH.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n#ifdef USE_FOG\ndirectLight.color *= cloudShade();\nif(uFSh.z>.5)directLight.direction=normalize((viewMatrix*vec4(uSun,0.)).xyz);\n#endif')
    // moonlight is too weak to throw a shadow worth drawing, and leaving it out means nothing jumps when a flare lights or dies
    .replace('( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ]', '( directLight.visible && receiveShadow && uFSh.z<.5 ) ? getShadow( directionalShadowMap[ i ]')
    // on flare nights the one shadow map is thrown from the flare instead of the moon: uFSh says how strongly each of the two flares uses it
    .replace('IncidentLight directLight;', 'IncidentLight directLight;\nfloat flSh=1.;\n#if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0\nif(receiveShadow&&uFSh.x+uFSh.y>.004){DirectionalLightShadow fs_=directionalLightShadows[0];flSh=getShadow(directionalShadowMap[0],fs_.shadowMapSize,fs_.shadowBias,fs_.shadowRadius,vDirectionalShadowCoord[0]);}\n#endif')
    .replace('getPointLightInfo( pointLight, geometryPosition, directLight );', 'getPointLightInfo( pointLight, geometryPosition, directLight );\n#if UNROLLED_LOOP_INDEX == 3\ndirectLight.color*=mix(1.,flSh,uFSh.x);\n#elif UNROLLED_LOOP_INDEX == 4\ndirectLight.color*=mix(1.,flSh,uFSh.y);\n#endif');
  // a lamp that is not lit costs nothing. There are five of them, for flashes, fires and flares, and most of the time all are out
  { const a = 'pointLight = pointLights[ i ];', cut = CH.lights_fragment_begin.indexOf(a), end = CH.lights_fragment_begin.indexOf('#pragma unroll_loop_end', cut), body = CH.lights_fragment_begin.slice(cut, end), call = body.lastIndexOf('}');
    CH.lights_fragment_begin = CH.lights_fragment_begin.slice(0, cut) + a + '\nif(pointLight.color.r+pointLight.color.g+pointLight.color.b>0.){' + body.slice(a.length, call) + '}\n}\n' + CH.lights_fragment_begin.slice(end); }
  CH.lights_pars_begin = 'uniform vec3 uFSh;\n' + CH.lights_pars_begin;
  // every built-in material goes through this so it gets the shared uniforms
  G.mat = (m, hook) => { m.onBeforeCompile = s => { for (const k of ['uSun', 'uTime', 'uSunCol', 'uAmb', 'uFogCol', 'uFogDen', 'uMist', 'uGloom', 'uCSh', 'uRain', 'uSky', 'uSkyK', 'uFP', 'uFSh', 'uBurn', 'uBurnK', 'uAsh']) s.uniforms[k] = U[k]; if (hook) hook(s); }; m.customProgramCacheKey = () => hook ? hook.key || hook.toString() : 'base'; return m; };

  // illumination flares: the same falloff as the scene's point lights, for shaders that light themselves
  G.BURNLIB = 'uniform vec4 uBurn[3];uniform float uBurnK[3];uniform vec4 uAsh;float burnAt(vec2 q,float j){float b=smoothstep(11.,6.,min(distance(q,uAsh.xy),distance(q,uAsh.zw))+j*.5)*.9;for(int i=0;i<3;i++){vec2 a=uBurn[i].xy,d=uBurn[i].zw-a;float t=clamp(dot(q-a,d)/max(dot(d,d),.01),0.,1.);b=max(b,smoothstep(16.,9.,distance(q,a+d*t)+j)*uBurnK[i]);}return b;}';
  G.FLARELIB = `uniform vec4 uFP[3];\n#ifndef FLN\n#define FLN 3\n#endif\nvec3 gFK=vec3(1.);\nvec3 flareAt(vec3 P,vec3 n,float wrap){vec3 s=vec3(0.);for(int i=0;i<FLN;i++){if(uFP[i].w<=0.)continue;vec3 v=uFP[i].xyz-P;float d=max(length(v),i>1?5.:1.);float w=clamp(1.-pow(d/260.,4.),0.,1.);s+=(i>1?vec3(1.05,.50,.17):vec3(1.,.80,.55))*(uFP[i].w*gFK[i]*pow(d,i>1?-1.6:-1.25)*(i>1?2.6:1.)*w*w*max(dot(n,v/d)*(1.-wrap*(i>1?.35:1.))+wrap*(i>1?.35:1.),0.)*.3183);}return s;}
  vec3 flareGlint(vec3 P,vec3 R,float k){vec3 s=vec3(0.);for(int i=0;i<FLN;i++){if(uFP[i].w<=0.)continue;vec3 v=uFP[i].xyz-P;vec3 q=R-normalize(v);q.y*=.30;float a=max(1.-dot(q,q)*.5,0.);s+=(i>1?vec3(1.,.40,.10)*.45:vec3(1.,.86,.64)*.7)*uFP[i].w*(pow(a,k*4.)*.014+pow(a,k*.5)*.0005+pow(a,k*.10)*.00012);}return s;}`;
  G.NOISE = NOISE; G.SKYFN = SKYFN;
  const river = G.river, height = G.h, camps = G.camps, bridge = { x: river(4), z: 4 };

  // the limestone towers are packed as steps from one number to the next, a byte where they fit (tools/land/karst.py)
  G.prepKarst = async () => { const f = await G.blobs.karst.arrayBuffer(), hl = new DataView(f).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(f, 4, hl))), b = new Uint8Array(f, 4 + hl); G.karst = {};
    for (const k in H) { const m = H[k], n = m.n, P = new Float32Array(n * 3), N = new Int8Array(n * 4), A = new Uint8Array(n * 4), I = new Uint16Array(m.t * 3), g = new THREE.BufferGeometry(); let p = m.at; const run = (c, put) => { for (let i = 0, v = 0; i < c; i++) { let z = b[p++]; if (z > 254) { z = b[p] | b[p + 1] << 8; p += 2; } v += z & 1 ? -(z + 1 >> 1) : z >> 1; put(i, v); } };
      for (let q = 0; q < 3; q++) run(n, (i, v) => { P[i * 3 + q] = v * m.s + m.lo[q]; }); for (let q = 0; q < 3; q++) run(n, (i, v) => { N[i * 4 + q] = v * 2; }); for (let q = 0; q < 3; q++) run(n, (i, v) => { A[i * 4 + q] = v * 4; }); run(m.t * 3, (i, v) => { I[i] = v; });
      g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(N, 4), 3, 0, true)); g.setAttribute('aRock', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(A, 4), 3, 0, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); G.karst[k] = g; } };

  G.buildWorld = (scene, lowPower, renderer) => {
    const sizeK = lowPower ? .55 : 1;
    scene.fog = new THREE.FogExp2(0, .002);

    // ---------- sky ----------
    // the sky is drawn last, just in front of the farthest depth there is. At exactly the farthest, a graphics card that rounds up leaves it black
    const skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=vec4(p.xy,p.w*.99999,p.w);}',
      fragmentShader: `varying vec3 vD;uniform float uTime,uDisc,uStars,uFlash,uGlow,uCloud;uniform vec3 uSun,uSunCol;${NOISE}${FOGLIB}${SKYFN}
      // heaped round puffs with creases between them
      float puff(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*abs(vn(p)*2.-1.);p=mat2(.8,.6,-.6,.8)*p*2.07+vec2(17.1,9.2);a*=.52;}return s;}
      // the packed picture only has a few steps of deep blue to work with: where there is no cloud, the average of a ring of samples hides the edges between them. Each sample counts by how near it is to the middle one, so a cloud close by leaves no outline
      vec3 skyFine(vec3 d){float el=degrees(asin(clamp(d.y,-.02,1.)));vec2 uv=vec2(atan(d.x,d.z)/6.2831853+1.,pow(clamp((el+1.)/91.,.0005,1.),.588235)),r=vec2(.0045/max(.25,1.-d.y),.011);vec3 c=textureLod(uSky,uv,0.).rgb,m=c*.5;float w=.5;
        float a=h21(gl_FragCoord.xy)*6.283;for(int i=0;i<10;i++){float k=float(i),q=a+k*2.39996;vec3 t=textureLod(uSky,uv+vec2(cos(q),sin(q))*sqrt((k+.5)*.1)*r,skyLod(3.)).rgb,e=abs(t-c);float g=1.-smoothstep(.006,.026,max(e.r,max(e.g,e.b)));m+=t*g;w+=g;}c=m/w;
        // the picture is too small to hold the billows of a cloud: they are added here, lit from the side the sun is on. Only cloud is touched, which is whatever is not blue
        float cl=uCloud*smoothstep(.62,.92,c.r/max(c.b,.01))*smoothstep(.06,.16,d.y);if(cl>.01){vec2 p=d.xz/(1.+d.y)*11.,s=normalize(uSun.xz/(1.+uSun.y)-d.xz/(1.+d.y)+1e-3)*.13; /* laid on without a join anywhere */p+=(vec2(vn(p*.9+3.),vn(p*.9+11.))-.5)*.5;float a0=puff(p),a1=puff(p+s),big=vn(p*.55+5.);
          c*=1.+cl*(clamp((a0-a1)*.55,-.10,.10)+(a0-.42)*.16+(big-.5)*.16);c=mix(c,vec3(dot(c,vec3(.33)))*vec3(.985,1.,1.03),cl*.6);}
        c+=(h21(gl_FragCoord.xy+7.3)-.5)*.0035;return c*c*6.*uSkyK+uFlash*vec3(.5,.55,.65);}
      void main(){vec3 d=normalize(vD);vec3 c=skyFine(vec3(d.x,max(d.y,-.012),d.z));float s=dot(d,uSun),lum=dot(c,vec3(.33));
        if(uStars>0.&&d.y>0.)for(int i=0;i<2;i++){float k=i<1?95.:210.;vec2 g=vec2(atan(d.z,d.x)*k*.9,asin(d.y)*k),id=floor(g);float r=h21(id+float(i)*17.);vec2 j=vec2(h21(id+3.),h21(id+9.))*.6+.2;float st=step(.955,r)*smoothstep(i<1?.13:.2,.0,length((fract(g)-j)*vec2(max(cos(asin(d.y)),.2),1.)));c+=st*.30*(.35+1.5*pow(h21(id+5.),4.))*(.8+.2*sin(uTime*3.+r*900.))*smoothstep(.03,.35,d.y)*smoothstep(.075,.03,lum)*mix(vec3(1.,.9,.78),vec3(.8,.9,1.),h21(id+7.));}
        float disc=smoothstep(uDisc-.00004,uDisc+.00004,s)*step(uDisc,.99999);
        if(uStars>0.){vec3 mx=normalize(cross(vec3(0.,1.,0.),uSun)),my=cross(uSun,mx);vec2 q=vec2(dot(d,mx),dot(d,my))/.014;c=mix(c,vec3(.9,.95,1.)*(.95-.38*smoothstep(.42,.62,fb(q*1.6+4.))),disc);c+=vec3(.5,.65,.9)*(pow(max(s,0.),900.)*.35+pow(max(s,0.),60.)*.035);}
        else{c+=uSunCol*(disc*14.+pow(max(s,0.),1400.)*3.+pow(max(s,0.),180.)*.55)*uGlow;}
        gl_FragColor=vec4(c,0.);}`
    });
    const sky = new THREE.Mesh(new THREE.SphereGeometry(10, 40, 24), skyMat); sky.frustumCulled = false; sky.layers.enable(2); sky.renderOrder = G.ORDER.sky; scene.add(sky);

    // ---------- light ----------
    const sun = new THREE.DirectionalLight(0xffffff, 3), hemi = new THREE.HemisphereLight(0xffffff, 0x444422, 1);
    sun.castShadow = !lowPower; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 10; sc.far = 640; sun.shadow.bias = -.0006; sun.shadow.normalBias = .35;
    scene.add(sun, sun.target, hemi);
    G.sun = sun; G.hemi = hemi;

    G.buildLand(scene, lowPower);
    const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), ev = new THREE.Euler(), col = new THREE.Color(), k = new THREE.Color();

    // ---------- limestone towers on the skyline, in clusters, with trees rooted on their ledges ----------
    // the rock is one picture of cliff laid on from the two sides, large and again smaller (tools/land/rock.py). Its blue channel says where a plant could hold on, so the green breaks up along ledges and cracks
    const karstMat = G.mat(new THREE.MeshLambertMaterial({}), function karstHook(s) { s.uniforms.uRC = { value: G.tex.gr_rock_c }; s.uniforms.uRN = { value: G.tex.gr_rock_n };
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aRock;varying vec3 vK,vKn,vRock;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=(instanceMatrix*vec4(position,1.)).xyz;vRock=aRock;{mat3 im=mat3(instanceMatrix);vKn=im*(normal/vec3(dot(im[0],im[0]),dot(im[1],im[1]),dot(im[2],im[2])));}');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vK,vKn,vRock;uniform sampler2D uRC,uRN;vec3 kN;' + NOISE).replace('#include <color_fragment>', `#include <color_fragment>
      {kN=normalize(vKn);vec2 w=pow(abs(kN.xz)+.001,vec2(5.));w/=w.x+w.y;vec2 a=vec2(vK.z,vK.y)/150.,b=vec2(vK.x+61.,vK.y+23.)/150.;
      vec3 c=texture2D(uRC,a).rgb*w.x+texture2D(uRC,b).rgb*w.y,nA=texture2D(uRN,a).xyz,nB=texture2D(uRN,b).xyz;float hold=nA.z*w.x+nB.z*w.y;vec2 t1=(nA.xy*2.-1.)*w.x,t2=(nB.xy*2.-1.)*w.y;
      ${lowPower ? '' : `vec2 a2=a*3.7+.31,b2=b*3.7+.57;vec3 d=texture2D(uRC,a2).rgb*w.x+texture2D(uRC,b2).rgb*w.y,mA=texture2D(uRN,a2).xyz,mB=texture2D(uRN,b2).xyz;c*=mix(vec3(1.),d*2.9,.55);hold=hold*.75+(mA.z*w.x+mB.z*w.y)*.45;t1+=(mA.xy*2.-1.)*w.x*.6;t2+=(mB.xy*2.-1.)*w.y*.6;`}
      c=mix(vec3(dot(c,vec3(.3,.5,.2))),c,.72);vec3 rock=c*1.5*mix(vec3(.55,.57,.58),vec3(1.12,1.07,.97),vRock.z);
      float lf=vn(vK.xz*.42+vK.y*.31)*.6+vn(vK.zy*.95+vK.x*.5)*.4,gr=smoothstep(.44,.60,vRock.y*.80+hold*.62+(lf-.5)*.30);
      vec3 leaf=mix(vec3(.030,.044,.013),vec3(.088,.108,.034),lf)*(.5+lf);diffuseColor.rgb=mix(rock,leaf,gr)*(.26+1.0*vRock.x);
      kN=normalize(kN+(vec3(t2.x,t1.y+t2.y,t1.x))*1.5*(1.-gr*.7)+(vec3(vn(vK.zy*.8),0.,vn(vK.xy*.8+9.))-vec3(.5,0.,.5))*gr*1.1);}`).replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(kN,0.)).xyz);'); });
    const kd = { k5: [], k12: [], k23: [] }, ledge = [], kk = Object.keys(kd);
    [[.42, 690, 4, 200], [1.32, 800, 5, 250], [2.35, 640, 3, 170], [3.25, 820, 5, 240], [-2.42, 900, 4, 230], [-.62, 760, 4, 235], [-1.52, 1180, 3, 150]].forEach(([a, r, n, h], c) => { for (let i = 0; i < n; i++) { const b = a + (i - (n - 1) / 2) * rr(.075, .115), q2 = r * rr(.88, 1.2), x = Math.cos(b) * q2, z = Math.sin(b) * q2, H = h * (i === (c % n) ? 1 : rr(.42, .82)), k = kk[(c + i) % 3], w = H * rr(.78, 1.12), turn = rr(0, 6.28); mtx.compose(new THREE.Vector3(x, height(x, z) - H * .10, z), q.setFromEuler(ev.set(0, turn, 0)), new THREE.Vector3(w, H, w * rr(.85, 1.15))); const M = mtx.clone(); M.c = c; M.r = turn; kd[k].push(M); } });
    // trees stand on real ledges and are set back a little from the edge, never out in the air. They have their own dice, so carving the rock afresh moves nothing else
    const RL = G.seeded(690), rl = (a, b) => a + RL() * (b - a);
    for (const k of kk) { const g = G.karst[lowPower ? k + '_low' : k], P = g.attributes.position, Nn = g.attributes.normal, V = g.attributes.aRock, v = new THREE.Vector3(); kd[k].forEach(M => { for (let t = 0, made = 0; t < 2600 && made < (lowPower ? 150 : 520); t++) { const id = RL() * P.count | 0, ny = Nn.getY(id); if (V.getY(id) < .55 || ny < .42) continue; v.fromBufferAttribute(P, id).applyMatrix4(M); const s = rl(.55, 1.15), nx = Nn.getX(id), nz = Nn.getZ(id), l = rl(.4, 2) / Math.max(.2, Math.hypot(nx, nz)), c = Math.cos(M.r), q = Math.sin(M.r); ledge.push([v.x - (nx * c + nz * q) * l, v.y - (1.2 + (1 - ny) * 3) * s, v.z - (nz * c - nx * q) * l, s]); made++; } });
      // one mesh for each cluster, so the ones behind you are not drawn. The river's mirror gets the light one
      for (const c of new Set(kd[k].map(M => M.c))) for (const [q, lay] of lowPower ? [[k + '_low', 0]] : [[k, 0], [k + '_low', 2]]) { const L = kd[k].filter(M => M.c === c), m = new THREE.InstancedMesh(G.karst[q], karstMat, L.length); L.forEach((M, i) => m.setMatrixAt(i, M)); m.computeBoundingSphere(); m.layers.set(lay); scene.add(m); } }
    R = G.seeded(-1177415525); // straw stacks and all that follows lie where they always have

    // ---------- camps and the bridge ----------
    // straw stacks out on the dry fields, in three shapes. Clear of the place where the film brings a ship down
    const stacks = []; for (let i = 0; i < 900 && stacks.length < 30; i++) { const x = rr(-190, 190), z = rr(-190, 190), pl = G.plot(x, z); if (pl && pl.kind > 1 && pl.edge > 1.2 && pl.edge < 3) stacks.push({ x, y: height(x, z), z, a: rr(0, 6), s: rr(.55, 1), v: rr(.80, 1.08) }); }
    for (const o of stacks) o.k = ['haystack', 'haystack2', 'haystack', 'haystack3'][o.a * 97 & 3];
    G.buildCamps(scene, stacks.filter(o => Math.hypot(o.x + 45, o.z - 30) > 14)); G.buildBridge(scene, bridge.x, bridge.z);

    G.bakeTint(renderer); G.growFlora(scene, lowPower, renderer); G.finishCanopy(renderer);
    { const L = ledge.map(([x, y, z, s]) => ({ k: G.pick(['mid0', 'mid1', 'shrub0', 'shrub1', 'slim0', 'mid0']), x, y, z, s, r: rr(0, 6.28), sy: 1, c: G.tintAt(x, z).multiplyScalar(.9) })); for (let i = 0; i < 4; i++) { const l = L.filter(t => (t.x > 0) + 2 * (t.z > 0) === i); if (l.length) G.plantFar(l); } }

    // ---------- rain: thin camera-facing streaks that fade and thin out with distance ----------
    const rn = lowPower ? 3000 : 12000, rp = new Float32Array(rn * 12), rs = new Float32Array(rn * 12), ri = []; for (let i = 0; i < rn; i++) { const x = rr(-1, 1), y = rr(0, 1), z = rr(-1, 1), w = rr(.55, 1.25); for (let k = 0; k < 4; k++) { rp.set([x, y, z], i * 12 + k * 3); rs.set([k & 1 ? 1 : -1, k >> 1, w], i * 12 + k * 3); } const o = i * 4; ri.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
    const rgx = new THREE.BufferGeometry(); rgx.setAttribute('position', new THREE.BufferAttribute(rp, 3)); rgx.setAttribute('q', new THREE.BufferAttribute(rs, 3)); rgx.setIndex(ri);
    const rain = new THREE.Mesh(rgx, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uTime: U.uTime, uCam: { value: new THREE.Vector3() }, uVel: { value: new THREE.Vector3() }, uRain: U.uRain }, vertexShader: 'attribute vec3 q;uniform float uTime;uniform vec3 uCam,uVel;varying float vA;varying vec2 vQ;void main(){vec3 b=vec3(30.,34.,30.);vec3 p=position*b;float sp=27.+9.*q.z;p.y=mod(p.y-uTime*sp-uCam.y,b.y)-15.;p.x=mod(p.x-uTime*4.-uCam.x+30.,60.)-30.;p.z=mod(p.z-uTime*1.5-uCam.z+30.,60.)-30.;float d=length(p);vec3 rv=vec3(-4.,-sp,-1.5)-uVel;vec3 ax=-normalize(rv),sd=normalize(cross(ax,p));float w=max(.0022*q.z,d*.00062);p+=ax*(q.y-.5)*(.62+.35*q.z)+sd*q.x*w;vQ=vec2(q.x,q.y);vA=.38*(.45+.55*fract(q.z*37.))*min(1.,.3+.0022*q.z/w)*smoothstep(2.5,6.,length(p.xz))*(1.-smoothstep(18.,30.,d));gl_Position=projectionMatrix*viewMatrix*vec4(p+uCam,1.);}', fragmentShader: 'varying float vA;varying vec2 vQ;uniform float uRain;void main(){/* multisampling can read just outside the streak, where this must not go below nothing */float a=max(0.,1.-vQ.x*vQ.x)*smoothstep(0.,.35,vQ.y)*(1.-smoothstep(.65,1.,vQ.y));gl_FragColor=vec4(.62,.68,.70,vA*a*uRain);}' })); rain.frustumCulled = false; rain.visible = false; scene.add(rain); G.rain = rain;

    // ---------- moods ----------
    let pm = null; const envS = new THREE.Scene(); envS.add(new THREE.Mesh(sky.geometry, skyMat));
    G.setMood = (name, renderer) => { if (U.uReflOn) U.uReflOn.value = 0; /* the mirror must not show the last mission's light */ const m = G.moods[name]; G.mood = m; G.moodName = name; const v = U.uSun.value.set(...m.sun).normalize(), L = Math.max(...m.sunL), hv = new THREE.Vector3(...m.skyK).multiplyScalar(.55);
      U.uSky.value = G.tex['sky_' + m.sky]; for (const k in G.tex) if (k.startsWith('sky_') && k !== 'sky_' + m.sky) G.tex[k].dispose(); U.uSkyK.value.set(...m.skyK); U.uSunCol.value.setRGB(...m.sunL.map(c => c / L)).multiplyScalar(m.stars ? .5 : 1); U.uGlow.value = m.glow; U.uDisc.value = m.disc ? Math.cos(m.disc * Math.PI / 180) : 2; U.uStars.value = m.stars; U.uFogCol.value.setRGB(hv.x, hv.y, hv.z); U.uFogSun.value.copy(U.uFogCol.value); U.uFogDen.value = m.den; U.uAmb.value = m.amb; U.uWater.value.set(m.water); U.uRain.value = m.rain; U.uMist.value = m.mist; U.uGloom.value = m.gloom || 0; U.uCloud.value = m.cloud || 0; U.uCSh.value = m.csh; U.uWind.value = m.wind;
      U.uSunL.value.setRGB(...m.sunL); U.uHemS.value.setRGB(...m.hemS); U.uHemG.value.setRGB(...m.hemG); U.uAmbL.value.setRGB(...m.hemS).lerp(U.uHemG.value, .25); rain.visible = !!m.rain; for (const b of G.bladeMats) b.color.setScalar(m.stars ? .10 : m.rain ? .6 : 1);
      sun.color.setRGB(...m.sunL.map(c => c / L)); sun.intensity = L * Math.PI; hemi.color.setRGB(...m.hemS); hemi.groundColor.setRGB(...m.hemG); hemi.intensity = Math.PI; G.lightDir = v.clone(); if (v.y < .2) { G.lightDir.y = .2; G.lightDir.normalize(); } G.bakeFar(renderer);
      if (!pm) pm = new THREE.PMREMGenerator(renderer); if (G.envRT) G.envRT.dispose(); G.envRT = pm.fromScene(envS, .02, .1, 50); scene.environment = G.envRT.texture; };
    G.focusLight = (x, z) => { U.uFocus.value.set(x, 0, z); const s = 220 / 2048 * 4; x = Math.round(x / s) * s; z = Math.round(z / s) * s; sun.target.position.set(x, 0, z); sun.position.copy(G.lightDir).multiplyScalar(300).add(sun.target.position); sun.shadow.camera = moonCam; sun.shadow.bias = -.0006; U.uFSh.value.z = G.mood && G.mood.stars && !lowPower ? 1 : 0; if (U.uFSh.value.z && flareK > 0) flareSun(x, z); };
    // a burning flare takes over the shadow map from the moon. It hangs low, so it needs a wide open eye rather than a parallel one
    const moonCam = sun.shadow.camera, flareCam = new THREE.PerspectiveCamera(115, 1, 14, 230); let flareK = 0; const flareP = new THREE.Vector3();
    const flareSun = (x, z) => { sun.position.copy(flareP); sun.target.position.set((x + flareP.x * 2) / 3, 0, (z + flareP.z * 2) / 3); sun.shadow.camera = flareCam; sun.shadow.bias = -.0009; };
    G.flareShadow = (i, p, k) => { flareK = lowPower ? 0 : k; U.uFSh.value.x = i ? 0 : flareK; U.uFSh.value.y = i ? flareK : 0; if (p) flareP.copy(p); };
  };
}
