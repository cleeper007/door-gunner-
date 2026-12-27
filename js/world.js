// The valley: sky, light, fog, terrain, river, paddies, jungle, camps, mountains.
{
  const { clamp, lerp, smooth, fbm, noise } = G, C = h => new THREE.Color(h);
  const R = G.seeded(1968), rr = (a, b) => a + R() * (b - a);

  // ---------- shared uniforms and lighting moods ----------
  const U = G.U = {
    uTime: { value: 0 }, uSun: { value: new THREE.Vector3(0, .2, -1) }, uTop: { value: C(0) }, uMid: { value: C(0) }, uHor: { value: C(0) },
    uSky: { value: null }, uSkyK: { value: new THREE.Vector3(1, 1, 1) }, uSunCol: { value: C(0) }, uGlow: { value: 1 }, uDisc: { value: .997 }, uCloud: { value: .4 }, uCloudLit: { value: C(0) }, uCloudDark: { value: C(0) }, uStars: { value: 0 },
    uFogCol: { value: C(0) }, uFogSun: { value: C(0) }, uFogDen: { value: .002 }, uAmb: { value: 1 }, uWater: { value: C(0x4a3a1e) }, uRain: { value: 0 }, uFlash: { value: 0 }, uMist: { value: 0 }, uCSh: { value: 0 }, uSunL: { value: C(0) }, uAmbL: { value: C(0) }, uHemS: { value: C(0) }, uHemG: { value: C(0) }, uReflPass: { value: 0 }, uHeli: { value: new THREE.Vector4(0, -1e4, 0, 0) }, uHeliSpin: { value: 0 }, uRigInv: { value: new THREE.Matrix4() }, uFSh: { value: new THREE.Vector3() }, uSunR: { value: new THREE.Vector3(0, 1, 0) }, uFP: { value: [new THREE.Vector4(0, 78, 0, 0), new THREE.Vector4(0, 78, 0, 0), new THREE.Vector4(0, 78, 0, 0)] },
    uBurn: { value: [0, 1, 2].map(() => new THREE.Vector4(9e3, 9e3, 9e3, 9e3)) }, uBurnK: { value: [0, 0, 0] } // strips burnt by napalm: ends of each strip, and how far gone it is
  };
  // light levels are in the same units as the rendered skies (tools/sky/sky.c): sunL = sunlight, hemS / hemG = light from above / below
  G.moods = {
    dusk: { sky: 'dusk', skyK: [1, .97, 1.0], sun: [-.30, .125, -1], disc: .85, sunL: [2.15, 1.30, .66], hemS: [.36, .42, .53], hemG: [.15, .125, .08], ray: .19, mist: .006, csh: .35, den: .00096, glow: .47, amb: 1, water: '#6b5334', exp: 1.12, stars: 0, rain: 0 },
    haze: { sky: 'haze', skyK: [.94, 1, 1.09], sun: [.55, .62, -.75], disc: .7, sunL: [2.35, 2.12, 1.76], hemS: [.42, .50, .63], hemG: [.15, .15, .09], ray: .12, mist: .006, csh: .5, den: .00104, glow: .4, amb: 1.05, water: '#76643f', exp: 1.0, stars: 0, rain: 0 },
    monsoon: { sky: 'monsoon', skyK: [.80, .90, .95], sun: [.4, .7, -.6], disc: 0, sunL: [.26, .29, .30], hemS: [.40, .46, .49], hemG: [.10, .115, .085], ray: 0, mist: .010, csh: .15, den: .0030, glow: .08, amb: .75, water: '#6a5b3c', exp: 1.18, stars: 0, rain: 1 },
    night: { sky: 'night', skyK: [.055, .085, .130], sun: [.35, .42, -.9], disc: .8, sunL: [.19, .28, .46], hemS: [.046, .070, .112], hemG: [.018, .025, .034], ray: .2, mist: .005, csh: .35, den: .0014, glow: .10, amb: .2, water: '#3b4238', exp: 1.5, sat: .62, stars: 1, rain: 0 },
    dawn: { sky: 'dawn', skyK: [.92, .82, .90], sun: [.42, .062, -1], disc: 1.0, sunL: [2.2, .98, .42], hemS: [.37, .37, .47], hemG: [.14, .105, .075], ray: .28, mist: .011, csh: .35, den: .0014, glow: .7, amb: .9, water: '#5f4630', exp: 1.08, stars: 0, rain: 0 }
  };

  const NOISE = `
  float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+vec2(17.1,9.2);a*=.5;}return s;}`;
  // the sky dome is a baked picture; haze takes its colour from the blurred horizon of that same picture, so far hills melt into it
  const SKYFN = 'vec3 skyBase(vec3 d){return skyTex(d,0.)+uFlash*vec3(.5,.55,.65);}';
  // haze lies low: the peaks stand up out of it and their feet are lost (airFog, below)
  const FOGLIB = G.FOGLIB = `uniform vec3 uSkyK;uniform float uFogDen,uMist;uniform sampler2D uSky;
  vec3 skyTex(vec3 d,float lod){float el=degrees(asin(clamp(d.y,-.02,1.)));vec3 c=textureLod(uSky,vec2(atan(d.x,d.z)/6.2831853+1.,pow(clamp((el+1.)/91.,0.0005,1.),.588235)),lod).rgb;return c*c*c*6.*uSkyK;}
  float fgH(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float fgN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(fgH(i),fgH(i+vec2(1,0)),f.x),mix(fgH(i+vec2(0,1)),fgH(i+vec2(1,1)),f.x),f.y);}
  vec3 airFog(vec3 c,vec3 dir,float d){float hy=smoothstep(35.,210.,cameraPosition.y+dir.y*d),f=exp(-uFogDen*uFogDen*d*d*(1.-.66*hy));float dy=abs(dir.y)<.003?-.003:dir.y,y0=max(cameraPosition.y,0.),y1=max(y0+dy*d,0.);
    float m=uMist*6.5/abs(dy)*abs(exp(-y1/6.5)-exp(-y0/6.5));vec2 w=(cameraPosition+dir*d).xz;m*=.3+1.5*smoothstep(.3,.75,fgN(w*.015+uTime*.02)*.65+fgN(w*.047-uTime*.03)*.35);
    f*=exp(-m*smoothstep(6.,40.,d));return mix(c,skyTex(normalize(vec3(dir.x,.035+max(dir.y,0.)*mix(.6,.22,hy),dir.z)),7.7),(1.-f)*.98);}`;
  const CH = THREE.ShaderChunk;
  CH.fog_pars_vertex = '#ifdef USE_FOG\nvarying vec3 vFogV;\n#endif';
  CH.fog_vertex = '#ifdef USE_FOG\nvFogV = mvPosition.xyz;\n#endif';
  CH.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vFogV;uniform vec3 uSun,uSunCol;uniform float uTime,uAmb,uCSh;${FOGLIB}
  float cloudShade(){vec2 w=cameraPosition.xz+(vec4(vFogV,0.)*viewMatrix).xz;w=w*.0062+uTime*vec2(.012,.005);return 1.-uCSh*smoothstep(.42,.66,fgN(w)*.6+fgN(w*2.1+7.)*.28+fgN(w*4.7)*.12);}
  // the shadow of the ship the player is in, thrown along the sun onto whatever lies under it. uHeli: middle of the hull, height, and the way round the orbit
  uniform vec4 uHeli;uniform float uHeliSpin;
  float heliShade(){vec3 p=cameraPosition+(vec4(vFogV,0.)*viewMatrix).xyz;float h=uHeli.y-p.y;if(h<3.||uSun.y<.12)return 1.;
    vec2 q=p.xz+uSun.xz*(h/uSun.y)-uHeli.xz;if(dot(q,q)>110.)return 1.;vec2 n=vec2(sin(uHeli.w),-cos(uHeli.w));float u=dot(q,n),v=dot(q,vec2(-n.y,n.x));
    float d=length(vec2(max(abs(u-.3)-1.5,0.),v))-1.1;d=min(d,length(vec2(u-clamp(u,-8.6,-1.2),v))-mix(.20,.52,clamp((u+8.6)/7.4,0.,1.)));
    d=min(d,max(abs(u+6.3)-.30,abs(v)-1.45));d=min(d,max(abs(u+8.4)-.55,abs(v)-.22));
    float body=1.-smoothstep(-.30,.30,d),r=length(vec2(u+.3,v)),a=atan(v,u+.3)-uHeliSpin,blade=1.-smoothstep(.12,.75,r*abs(sin(a)));
    return 1.-max(body*.93,(1.-smoothstep(6.9,7.45,r))*(.08+.34*blade));}
  #endif`;
  CH.fog_fragment = `#ifdef USE_FOG
    {vec3 fd=normalize((vec4(vFogV,0.)*viewMatrix).xyz);gl_FragColor.rgb=airFog(gl_FragColor.rgb,fd,length(vFogV));}
  #endif`;
  CH.lights_fragment_begin = CH.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n#ifdef USE_FOG\ndirectLight.color *= cloudShade()*heliShade();\nif(uFSh.z>.5)directLight.direction=normalize((viewMatrix*vec4(uSun,0.)).xyz);\n#endif')
    // moonlight is too weak to throw a shadow worth drawing, and leaving it out means nothing jumps when a flare lights or dies
    .replace('( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ]', '( directLight.visible && receiveShadow && uFSh.z<.5 ) ? getShadow( directionalShadowMap[ i ]')
    // on flare nights the one shadow map is thrown from the flare instead of the moon: uFSh says how strongly each of the two flares uses it
    .replace('IncidentLight directLight;', 'IncidentLight directLight;\nfloat flSh=1.;\n#if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0\nif(receiveShadow&&uFSh.x+uFSh.y>.004){DirectionalLightShadow fs_=directionalLightShadows[0];flSh=getShadow(directionalShadowMap[0],fs_.shadowMapSize,fs_.shadowBias,fs_.shadowRadius,vDirectionalShadowCoord[0]);}\n#endif')
    .replace('getPointLightInfo( pointLight, geometryPosition, directLight );', 'getPointLightInfo( pointLight, geometryPosition, directLight );\n#if UNROLLED_LOOP_INDEX == 3\ndirectLight.color*=mix(1.,flSh,uFSh.x);\n#elif UNROLLED_LOOP_INDEX == 4\ndirectLight.color*=mix(1.,flSh,uFSh.y);\n#endif');
  CH.lights_pars_begin = 'uniform vec3 uFSh;\n' + CH.lights_pars_begin;
  // every built-in material goes through this so it gets the shared uniforms
  G.mat = (m, hook) => { m.onBeforeCompile = s => { for (const k of ['uSun', 'uTime', 'uSunCol', 'uAmb', 'uFogCol', 'uFogDen', 'uMist', 'uCSh', 'uRain', 'uSky', 'uSkyK', 'uFP', 'uFSh', 'uBurn', 'uBurnK', 'uHeli', 'uHeliSpin']) s.uniforms[k] = U[k]; if (hook) hook(s); }; m.customProgramCacheKey = () => hook ? hook.key || hook.toString() : 'base'; return m; };

  // illumination flares: the same falloff as the scene's point lights, for shaders that light themselves
  G.BURNLIB = 'uniform vec4 uBurn[3];uniform float uBurnK[3];float burnAt(vec2 q,float j){float b=0.;for(int i=0;i<3;i++){vec2 a=uBurn[i].xy,d=uBurn[i].zw-a;float t=clamp(dot(q-a,d)/max(dot(d,d),.01),0.,1.);b=max(b,smoothstep(16.,9.,distance(q,a+d*t)+j)*uBurnK[i]);}return b;}';
  G.FLARELIB = `uniform vec4 uFP[3];\n#ifndef FLN\n#define FLN 3\n#endif\nvec3 gFK=vec3(1.);\nvec3 flareAt(vec3 P,vec3 n,float wrap){vec3 s=vec3(0.);for(int i=0;i<FLN;i++){vec3 v=uFP[i].xyz-P;float d=max(length(v),1.);float w=clamp(1.-pow(d/260.,4.),0.,1.);s+=(i>1?vec3(1.05,.50,.17):vec3(1.,.80,.55))*(uFP[i].w*gFK[i]*pow(d,i>1?-1.6:-1.25)*(i>1?2.6:1.)*w*w*max(dot(n,v/d)*(1.-wrap*(i>1?.35:1.))+wrap*(i>1?.35:1.),0.)*.3183);}return s;}
  vec3 flareGlint(vec3 P,vec3 R,float k){vec3 s=vec3(0.);for(int i=0;i<FLN;i++){vec3 v=uFP[i].xyz-P;vec3 q=R-normalize(v);q.y*=.30;float a=max(1.-dot(q,q)*.5,0.);s+=(i>1?vec3(1.,.40,.10)*.45:vec3(1.,.86,.64)*.7)*uFP[i].w*(pow(a,k*4.)*.022+pow(a,k*.5)*.0014+pow(a,k*.10)*.00022);}return s;}`;
  G.NOISE = NOISE; G.SKYFN = SKYFN;
  const river = G.river, height = G.h, camps = G.camps, bridge = { x: river(4), z: 4 };

  G.buildWorld = (scene, lowPower, renderer) => {
    const sizeK = lowPower ? .55 : 1;
    scene.fog = new THREE.FogExp2(0, .002);

    // ---------- sky ----------
    const skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
      fragmentShader: `varying vec3 vD;uniform float uTime,uDisc,uStars,uFlash,uGlow;uniform vec3 uSun,uSunCol;${NOISE}${FOGLIB}${SKYFN}
      // the packed picture only has a few steps of deep blue to work with: where there is no cloud, the average of a ring of samples hides the edges between them
      vec3 skyFine(vec3 d){float el=degrees(asin(clamp(d.y,-.02,1.)));vec2 uv=vec2(atan(d.x,d.z)/6.2831853+1.,pow(clamp((el+1.)/91.,.0005,1.),.588235)),r=vec2(.0045/max(.25,1.-d.y),.011);vec3 c=textureLod(uSky,uv,0.).rgb,m=vec3(0.);
        float a=h21(gl_FragCoord.xy)*6.283;for(int i=0;i<10;i++){float k=float(i),q=a+k*2.39996;m+=textureLod(uSky,uv+vec2(cos(q),sin(q))*sqrt((k+.5)*.1)*r,3.).rgb;}m*=.1;vec3 e=abs(c-m);c=mix(m,c,smoothstep(.004,.016,max(e.r,max(e.g,e.b))));c+=(h21(gl_FragCoord.xy+7.3)-.5)*.004;return c*c*c*6.*uSkyK+uFlash*vec3(.5,.55,.65);}
      void main(){vec3 d=normalize(vD);vec3 c=skyFine(vec3(d.x,max(d.y,-.012),d.z));float s=dot(d,uSun),lum=dot(c,vec3(.33));
        if(uStars>0.&&d.y>0.)for(int i=0;i<2;i++){float k=i<1?95.:210.;vec2 g=vec2(atan(d.z,d.x)*k*.9,asin(d.y)*k),id=floor(g);float r=h21(id+float(i)*17.);vec2 j=vec2(h21(id+3.),h21(id+9.))*.6+.2;float st=step(.955,r)*smoothstep(i<1?.13:.2,.0,length((fract(g)-j)*vec2(max(cos(asin(d.y)),.2),1.)));c+=st*.30*(.35+1.5*pow(h21(id+5.),4.))*(.8+.2*sin(uTime*3.+r*900.))*smoothstep(.03,.35,d.y)*smoothstep(.075,.03,lum)*mix(vec3(1.,.9,.78),vec3(.8,.9,1.),h21(id+7.));}
        float disc=smoothstep(uDisc-.00004,uDisc+.00004,s)*step(uDisc,.99999);
        if(uStars>0.){vec3 mx=normalize(cross(vec3(0.,1.,0.),uSun)),my=cross(uSun,mx);vec2 q=vec2(dot(d,mx),dot(d,my))/.014;c=mix(c,vec3(.9,.95,1.)*(.95-.38*smoothstep(.42,.62,fb(q*1.6+4.))),disc);c+=vec3(.5,.65,.9)*(pow(max(s,0.),900.)*.35+pow(max(s,0.),60.)*.035);}
        else{c+=uSunCol*(disc*14.+pow(max(s,0.),1400.)*3.+pow(max(s,0.),180.)*.55)*uGlow;}
        gl_FragColor=vec4(c,0.);}`
    });
    const sky = new THREE.Mesh(new THREE.SphereGeometry(10, 40, 24), skyMat); sky.frustumCulled = false; sky.layers.enable(2); sky.renderOrder = -10; scene.add(sky);

    // ---------- light ----------
    const sun = new THREE.DirectionalLight(0xffffff, 3), hemi = new THREE.HemisphereLight(0xffffff, 0x444422, 1);
    sun.castShadow = !lowPower; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = sc.bottom = -110; sc.right = sc.top = 110; sc.near = 10; sc.far = 640; sun.shadow.bias = -.0006; sun.shadow.normalBias = .35;
    scene.add(sun, sun.target, hemi);
    G.sun = sun; G.hemi = hemi;

    G.buildLand(scene, lowPower);
    const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), ev = new THREE.Euler(), col = new THREE.Color(), k = new THREE.Color();

    // ---------- limestone towers on the skyline, in clusters, with trees rooted on their ledges ----------
    const karstMat = G.mat(new THREE.MeshLambertMaterial({ vertexColors: true }), function karstHook(s) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aVeg;varying vec3 vK;varying float vVeg;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK=(instanceMatrix*vec4(position,1.)).xyz;vVeg=aVeg;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vK;varying float vVeg;vec4 gCr;vec3 gRk;' + NOISE).replace('#include <color_fragment>', `#include <color_fragment>
      {float a=vK.x*.72+vK.z*.69,b=vK.x*.69-vK.z*.72;float st=vn(vec2(a*.33,vK.y*.035))*.6+vn(vec2(b*.33,vK.y*.035))*.4,fi=vn(vec2(a*1.1,vK.y*.16)+b*.2),lf=vn(vK.xz*.5+vK.y*.37)*.6+vn(vK.zy*.9+vK.x*.5)*.4;float px=length(fwidth(vK)),g1=mix(.5,vn(vec2(a*.70+vK.y*.08,vK.y*.45)),1.-smoothstep(.45,1.1,px*.70)),g2=mix(.5,vn(vec2(b*1.5,vK.y*1.1+a*.45)),1.-smoothstep(.45,1.1,px*1.5)),warp=vn(vec2(a*.14,vK.y*.06))*2.4+vn(vec2(b*.45,a*.3))*.5+vn(vec2(a*.55,vK.y*.2))*.45/* ragged, so no two ledges line up into a mouth and eyes */,bed=abs(fract(vK.y/3.1+warp+a*.09/* dipping, never level */)-.5),cr=(1.-smoothstep(.03,.20,bed))*smoothstep(.50,.80,vn(vec2(b*.9,vK.y*.23)))*(1.-.55*smoothstep(.6,1.6,px)),jt=(1.-smoothstep(.02,.09,abs(vn(vec2(a*.75+vK.y*.07,vK.y*.05))-.5)))*smoothstep(.45,.7,lf),tuft=smoothstep(.66,.80,vn(vec2(a*.62,vK.y*.34)+warp)*.65+g1*.35);
      vec3 rock=(.42+.72*st*st)*(.72+.42*fi)*(.50+.68*g1+.36*g2)*vec3(.95,.94,.90)*(1.-.28*cr)*(1.-.24*jt);rock=mix(rock,rock*vec3(1.30,1.08,.76),smoothstep(.55,.80,vn(vec2(b*.21,vK.y*.09)))*.7);rock=mix(rock,vec3(.13,.19,.07)*(.5+g2),tuft*.9);gRk=vec3(g2-.5,(g1-.5)*1.1,(vn(vec2(a*.9,vK.y*.6))-.5)*(1.-smoothstep(.45,1.1,px*.9)));
      diffuseColor.rgb*=mix(rock,vec3(.35+1.25*lf),smoothstep(.35,.65,vVeg));
        // the green is forest: crowns about eight metres across, each rounded and lit on its own, dark in between
        float gv=smoothstep(.16,.42,vVeg+(lf-.5)*.5-st*.12+.04);gCr=vec4(0.);if(gv>.01){vec3 g=vK/7.6+vec3(lf*.5,fi*.3,st*.6),i0=floor(g-.5);float m=9.,id=0.;vec3 at=g;for(int e=0;e<8;e++){vec3 c=i0+vec3(e&1,(e>>1)&1,e>>2),o=fract(sin(vec3(dot(c,vec3(127.1,311.7,74.7)),dot(c,vec3(269.5,183.3,246.1)),dot(c,vec3(113.5,271.9,124.6))))*43758.545),p=c+.18+.64*o;float d=dot(g-p,g-p);if(d<m){m=d;at=p;id=o.x;}}
          m=sqrt(m);gCr=vec4(normalize(g-at+vec3(0.,.25,0.)),gv);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.050,.066,.020),vec3(.084,.088,.030),id)*mix(1.32,.44,smoothstep(.15,.74,m))*(.45+.55*vn(vK.xz*.9+vK.y*.7)+.5*vn(vK.zx*2.3-vK.y*1.7)),gv);}}`).replace('#include <normal_fragment_maps>','normal=normalize(normal+(viewMatrix*vec4(gRk*(1.-gCr.w),0.)).xyz*1.1);if(gCr.w>.01)normal=normalize(mix(normal,(viewMatrix*vec4(gCr.xyz,0.)).xyz,gCr.w*.46));'); });
    const kd = { k5: [], k12: [], k23: [] }, ledge = [], kk = Object.keys(kd), KM = {};
    [[.42, 690, 4, 200], [1.32, 800, 5, 250], [2.35, 640, 3, 170], [3.25, 820, 5, 240], [-2.42, 900, 4, 230], [-.62, 760, 4, 235], [-1.52, 1180, 3, 150]].forEach(([a, r, n, h], c) => { for (let i = 0; i < n; i++) { const b = a + (i - (n - 1) / 2) * rr(.075, .115), q2 = r * rr(.88, 1.2), x = Math.cos(b) * q2, z = Math.sin(b) * q2, H = h * (i === (c % n) ? 1 : rr(.42, .82)), k = kk[(c + i) % 3], w = H * rr(.78, 1.12); mtx.compose(new THREE.Vector3(x, height(x, z) - H * .10, z), q.setFromEuler(ev.set(0, rr(0, 6.28), 0)), new THREE.Vector3(w, H, w * rr(.85, 1.15))); kd[k].push(mtx.clone()); } });
    for (const k of kk) { const g = G.karst[k], P = g.attributes.position, Nn = g.attributes.normal, V = g.attributes.aVeg, m = KM[k] = new THREE.InstancedMesh(g, karstMat, kd[k].length), v = new THREE.Vector3(), nm = new THREE.Vector3(); kd[k].forEach((M, i) => { m.setMatrixAt(i, M); const e = M.elements, H = e[5]; for (let t = 0, made = 0; t < 3400 && made < (lowPower ? 150 : 760); t++) { const id = R() * P.count | 0; if (V.getX(id) < .42 || Nn.getY(id) < .20) continue; v.fromBufferAttribute(P, id).applyMatrix4(M); const s = rr(.55, 1.15); ledge.push([v.x + rr(-1.2, 1.2), v.y - 2.2 * s, v.z + rr(-1.2, 1.2), s]); made++; } }); m.computeBoundingSphere(); m.layers.enable(2); scene.add(m); }

    // ---------- camps and the bridge ----------
    const B = new G.Builder(), bam = '#8d7748', wood = '#6e5236';
    const at = (c, dx, dz) => { const ca = Math.cos(c.a), sa = Math.sin(c.a); return [c.x + dx * ca - dz * sa, c.z + dx * sa + dz * ca]; };
    const put = {}, place = (k, x, z, a, s = 1.36, sink = 0) => (put[k] || (put[k] = [])).push([x, height(x, z) - sink, z, a, s]);
    camps.forEach((c, n) => { const P = (k, dx, dz, a, s, sink) => place(k, ...at(c, dx, dz), -c.a + a, s, sink), v = n % 2 ? -1 : 1;
      P('hut', -9.5, -8.5, .35, 1.36); P('hut', 9.5, -7.5, -.6, 1.28); P('hut', -11, 7.5, 1.75, 1.32); P('shed', 9 * v, 8.5, 2.9 + v * .3, 1.36); P('bags', 0, -14, 1.77, 1.36); P('bags', 14.5, 1, 1.5, 1.36); P('stack', -3.5, -13.5, 0, 1.2); P('stack', -16.5, -2, 2, 1.35); P('jars', -5.2, -4.4, .6, 1.3); P('jars', 5.2, -3.8, 2.2, 1.2); P('jars', -6.6, 10.6, 4, 1.2);
      for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; if (i % 9 < 2) continue; let last = null; for (let s = 0; s < 6; s++) { const da = (s - 2.5) * .040, [px, pz] = at(c, Math.cos(a + da) * 19.5, Math.sin(a + da) * 19.5), fy = height(px, pz), h = rr(1.5, 1.9); B.cyl(.035, .045, h, 5, { at: [px, fy + h / 2 - .1, pz], rot: [rr(-.08, .08), 0, rr(-.08, .08)], color: bam, shade: () => rr(.7, 1.2) }); if (last) for (const y of [.55, 1.15]) B.tube([[last[0], last[1] + y, last[2]], [px, fy + y + rr(-.03, .03), pz]], .024, { color: bam, shade: () => .8 }, 1, 4); last = [px, fy, pz]; } } });
    // straw stacks out on the dry fields
    for (let i = 0, n = 0; i < 900 && n < 30; i++) { const x = rr(-190, 190), z = rr(-190, 190), pl = G.plot(x, z); if (pl && pl.kind > 1 && pl.edge > 1.2 && pl.edge < 3) { place('stack', x, z, rr(0, 6), rr(.8, 1.35)); n++; } }
    // one batch per camp, so the camps out of view cost nothing
    const near = (x, z) => camps.reduce((b, c, i) => Math.hypot(c.x - x, c.z - z) < Math.hypot(camps[b].x - x, camps[b].z - z) ? i : b, 0);
    for (const k in put) { const by = {}, mat = G.propMat(); for (const p of put[k]) (by[near(p[0], p[2])] ||= []).push([...p, rr(.86, 1.12)]); for (const l of Object.values(by)) { const m = new THREE.InstancedMesh(G.sculpt['p_' + k], mat, l.length); l.forEach(([x, y, z, a, s, v], i) => { mtx.compose(new THREE.Vector3(x, y, z), q.setFromEuler(ev.set(0, a, 0)), new THREE.Vector3(s, s, s)); m.setMatrixAt(i, mtx); m.setColorAt(i, col.setRGB(v, v, v)); }); m.computeBoundingSphere(); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; scene.add(m); } }
    { const y = 2.5, L2 = 46; for (let i = 0; i < 52; i++) B.box(L2 / 52 * rr(.72, .9), .1, rr(2.5, 2.75), { at: [bridge.x - L2 / 2 + (i + .5) * L2 / 52, y + Math.sin(i / 52 * Math.PI) * .7 + rr(-.025, .025), bridge.z + rr(-.08, .08)], rot: [rr(-.03, .03), rr(-.07, .07), rr(-.04, .04)], color: ['#5e4d3a', '#6a5a46', '#54432f', '#72634f'][i * 7 % 4], shade: () => rr(.75, 1.25) }); for (let i = 0; i <= 9; i++) for (const s of [-1, 1]) { const x = bridge.x - L2 / 2 + i * L2 / 9; B.cyl(.12, .14, 7, 5, { at: [x, 1, bridge.z + s * 1.35], rot: [s * .06, 0, 0], color: '#5a4630' }); if (i < 9) B.cyl(.05, .05, L2 / 9, 4, { at: [x + L2 / 18, y + 1.4 + Math.sin((i + .5) / 9 * Math.PI) * .6, bridge.z + s * 1.3], rot: [0, 0, Math.PI / 2], color: bam }); }
      // what the planks sit on: two long poles under them and a cross beam at every pair of posts
      for (let i = 0; i <= 9; i++) { const x = bridge.x - L2 / 2 + i * L2 / 9, u = (i + .5) / 9; B.cyl(.11, .11, 3, 6, { at: [x, y - .24 + Math.sin(i / 9 * Math.PI) * .7, bridge.z], rot: [Math.PI / 2, 0, 0], color: '#4a3a28' }); if (i < 9) for (const s of [-1, 1]) B.cyl(.09, .09, L2 / 9 + .1, 6, { at: [x + L2 / 18, y - .14 + Math.sin(u * Math.PI) * .7, bridge.z + s * 1.02], rot: [0, 0, Math.PI / 2 + Math.atan(.7 * Math.PI / L2 * Math.cos(u * Math.PI))], color: '#5a4a34' }); } }
    const campMat = G.mat(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), function campHook(s) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;' + NOISE).replace('#include <color_fragment>', '#include <color_fragment>\n{float a=vn(vec2((vW.x+vW.z)*13.,vW.y*2.2)),b=vn(vec2((vW.x-vW.z)*13.,vW.y*2.2)),c=fb(vW.xz*.8+vW.y);diffuseColor.rgb*=.42+.5*a+.42*b+.5*(c-.4);}'); });
    const cm = new THREE.Mesh(B.build(), campMat); cm.castShadow = cm.receiveShadow = true; cm.layers.enable(2); scene.add(cm);
    G.campAt = at;

    G.bakeTint(renderer); G.growFlora(scene, lowPower, renderer); G.finishCanopy(renderer);
    { const L = ledge.map(([x, y, z, s]) => ({ k: G.pick(['mid0', 'mid1', 'shrub0', 'shrub1', 'slim0', 'mid0']), x, y, z, s, r: rr(0, 6.28), sy: 1, c: G.tintAt(x, z).multiplyScalar(.9) })); for (let i = 0; i < 4; i++) { const l = L.filter(t => (t.x > 0) + 2 * (t.z > 0) === i); if (l.length) G.plantFar(l); } }

    // ---------- rain: thin camera-facing streaks that fade and thin out with distance ----------
    const rn = lowPower ? 3000 : 12000, rp = new Float32Array(rn * 12), rs = new Float32Array(rn * 12), ri = []; for (let i = 0; i < rn; i++) { const x = rr(-1, 1), y = rr(0, 1), z = rr(-1, 1), w = rr(.55, 1.25); for (let k = 0; k < 4; k++) { rp.set([x, y, z], i * 12 + k * 3); rs.set([k & 1 ? 1 : -1, k >> 1, w], i * 12 + k * 3); } const o = i * 4; ri.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
    const rgx = new THREE.BufferGeometry(); rgx.setAttribute('position', new THREE.BufferAttribute(rp, 3)); rgx.setAttribute('q', new THREE.BufferAttribute(rs, 3)); rgx.setIndex(ri);
    const rain = new THREE.Mesh(rgx, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uTime: U.uTime, uCam: { value: new THREE.Vector3() }, uVel: { value: new THREE.Vector3() }, uRain: U.uRain }, vertexShader: 'attribute vec3 q;uniform float uTime;uniform vec3 uCam,uVel;varying float vA;varying vec2 vQ;void main(){vec3 b=vec3(30.,34.,30.);vec3 p=position*b;float sp=27.+9.*q.z;p.y=mod(p.y-uTime*sp-uCam.y,b.y)-15.;p.x=mod(p.x-uTime*4.-uCam.x+30.,60.)-30.;p.z=mod(p.z-uTime*1.5-uCam.z+30.,60.)-30.;float d=length(p);vec3 rv=vec3(-4.,-sp,-1.5)-uVel;vec3 ax=-normalize(rv),sd=normalize(cross(ax,p));float w=max(.0022*q.z,d*.00115);p+=ax*(q.y-.5)*(.62+.35*q.z)+sd*q.x*w;vQ=vec2(q.x,q.y);vA=.25*(.45+.55*fract(q.z*37.))*min(1.,.25+.0022*q.z/w)*smoothstep(2.5,6.,length(p.xz))*(1.-smoothstep(18.,30.,d));gl_Position=projectionMatrix*viewMatrix*vec4(p+uCam,1.);}', fragmentShader: 'varying float vA;varying vec2 vQ;uniform float uRain;void main(){float a=(1.-vQ.x*vQ.x)*smoothstep(0.,.35,vQ.y)*smoothstep(1.,.65,vQ.y);gl_FragColor=vec4(.62,.68,.70,vA*a*uRain);}' })); rain.frustumCulled = false; rain.visible = false; scene.add(rain); G.rain = rain;

    // ---------- moods ----------
    let pm = null; const envS = new THREE.Scene(); envS.add(new THREE.Mesh(sky.geometry, skyMat));
    G.setMood = (name, renderer) => { const m = G.moods[name]; G.mood = m; G.moodName = name; const v = U.uSun.value.set(...m.sun).normalize(), L = Math.max(...m.sunL), hv = new THREE.Vector3(...m.skyK).multiplyScalar(.55);
      U.uSky.value = G.tex['sky_' + m.sky]; for (const k in G.tex) if (k.startsWith('sky_') && k !== 'sky_' + m.sky) G.tex[k].dispose(); U.uSkyK.value.set(...m.skyK); U.uSunCol.value.setRGB(...m.sunL.map(c => c / L)).multiplyScalar(m.stars ? .5 : 1); U.uGlow.value = m.glow; U.uDisc.value = m.disc ? Math.cos(m.disc * Math.PI / 180) : 2; U.uStars.value = m.stars; U.uFogCol.value.setRGB(hv.x, hv.y, hv.z); U.uFogSun.value.copy(U.uFogCol.value); U.uFogDen.value = m.den; U.uAmb.value = m.amb; U.uWater.value.set(m.water); U.uRain.value = m.rain; U.uMist.value = m.mist; U.uCSh.value = m.csh;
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
