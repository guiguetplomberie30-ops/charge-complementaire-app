/* Reconnaissance vocale de l'appli : tout se passe dans le téléphone, aucun son n'est envoyé.
   Détection de voix : Silero VAD (MIT). Transcription : Whisper base (OpenAI, MIT), encodeur retouché pour accepter des sons courts.
   Messages reçus : init, son, sourd, mode, choix. Messages envoyés : prog, pret, voix, txt, choix, err. */
'use strict';
let VAD,ENC,DEC,V,BASE,LANG='fr',PH=null,SOURD=false,LIB=false,FILE=Promise.resolve();
const H=8,D=64,SR=16000,out=m=>postMessage(m);
async function lit(n,cb){let c=null;try{c=await caches.open('ecoute-v1')}catch(e){}const u=BASE+n;let r=c&&await c.match(u);
 if(r){const b=await r.arrayBuffer();cb(b.byteLength);return b}
 r=await fetch(u);if(!r.ok)throw new Error(n+' '+r.status);const L=[];let k=0;const g=r.body.getReader();for(;;){const {done,value}=await g.read();if(done)break;L.push(value);k+=value.length;cb(k)}
 const b=new Uint8Array(k);k=0;for(const x of L){b.set(x,k);k+=x.length}
 if(c)try{await c.put(u,new Response(b,{headers:{'Content-Type':'application/octet-stream'}}))}catch(e){}
 return b.buffer}
async function init(m){BASE=m.base;const F={'ort-wasm-simd.wasm':10595041,'vad.onnx':2243022,'enc.onnx':23201500,'dec.onnx':53693315,'voc.json':700000},T=Object.values(F).reduce((a,b)=>a+b),K={};
 const p=n=>lit(n,k=>{K[n]=k;out({t:'prog',p:Math.min(99,Math.round(100*Object.values(K).reduce((a,b)=>a+b,0)/T))})});
 importScripts(BASE+'ort.wasm.min.js');const o={executionProviders:['wasm'],graphOptimizationLevel:'all'};ort.env.wasm.numThreads=1;ort.env.wasm.proxy=false;ort.env.logLevel='error';
 ort.env.wasm.wasmPaths={'ort-wasm-simd.wasm':URL.createObjectURL(new Blob([await p('ort-wasm-simd.wasm')],{type:'application/wasm'}))};
 /* un fichier à la fois : le téléphone n'a jamais tout en double en mémoire */
 V=JSON.parse(new TextDecoder().decode(await p('voc.json')));V.oct=V.t.map(s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)));V.maj=V.oct.map(b=>new TextDecoder().decode(b).toUpperCase());
 VAD=await ort.InferenceSession.create(await p('vad.onnx'),o);ENC=await ort.InferenceSession.create(await p('enc.onnx'),o);DEC=await ort.InferenceSession.create(await p('dec.onnx'),o);out({t:'pret'})}
/* spectre attendu par Whisper : 80 bandes, un pas toutes les 10 ms */
let FB,CO,SI,HN;function tables(){HN=new Float32Array(400);CO=new Float32Array(400);SI=new Float32Array(400);for(let i=0;i<400;i++){HN[i]=.5-.5*Math.cos(2*Math.PI*i/400);CO[i]=Math.cos(2*Math.PI*i/400);SI[i]=Math.sin(2*Math.PI*i/400)}
 const mel=x=>x<1000?x*3/200:15+Math.log(x/1000)*27/Math.log(6.4),inv=m=>m<15?m*200/3:1000*Math.exp((m-15)*Math.log(6.4)/27),P=[...Array(82).keys()].map(i=>inv(mel(8000)*i/81));
 FB=[...Array(80).keys()].map(k=>{const L=[];for(let j=0;j<201;j++){const f=j*40,w=Math.max(0,Math.min((f-P[k])/(P[k+1]-P[k]),(P[k+2]-f)/(P[k+2]-P[k+1])))*2/(P[k+2]-P[k]);if(w>0)L.push([j,w])}return L})}
/* transformée de 400 points en 16 × 25 : même résultat, dix fois moins de calcul */
function fft(x,re,im){const R=new Float32Array(400),I=new Float32Array(400);for(let a=0;a<16;a++)for(let k=0;k<25;k++){let r=0,i=0;for(let n=0;n<25;n++){const v=x[a+16*n],q=(n*k*16)%400;r+=v*CO[q];i-=v*SI[q]}R[a*25+k]=r;I[a*25+k]=i}
 for(let k=0;k<201;k++){let r=0,i=0;const m=k%25;for(let a=0;a<16;a++){const q=(a*k)%400,u=R[a*25+m],v=I[a*25+m];r+=u*CO[q]+v*SI[q];i+=v*CO[q]-u*SI[q]}re[k]=r;im[k]=i}}
function spectre(w){if(!FB)tables();const s=Math.max(5,Math.ceil(w.length/SR+1)),n=s*SR,k=n/160,x=new Float32Array(n+400);x.set(w.subarray(0,n),200);for(let i=0;i<200;i++){x[i]=x[400-i];x[n+200+i]=x[n+198-i]}
 const M=new Float32Array(80*k),f=new Float32Array(400),re=new Float32Array(201),im=new Float32Array(201);let mx=-1e9;
 for(let t=0;t<k;t++){for(let i=0;i<400;i++)f[i]=x[t*160+i]*HN[i];fft(f,re,im);for(let j=0;j<201;j++)re[j]=re[j]*re[j]+im[j]*im[j];for(let b=0;b<80;b++){let v=0;for(const [j,c] of FB[b])v+=c*re[j];v=Math.log10(Math.max(v,1e-10));M[b*k+t]=v;if(v>mx)mx=v}}
 for(let i=0;i<M.length;i++)M[i]=(Math.max(M[i],mx-8)+4)/4;return new ort.Tensor('float32',M,[1,80,k])}
const vide=()=>{const p={};for(const n of DEC.inputNames)if(n.startsWith('past'))p[n]=new ort.Tensor('float32',new Float32Array(0),[1,H,0,D]);return p};
/* un pas du décodeur ; rend les probabilités (log) du mot suivant et la mémoire */
async function pas(ids,mem,suite,h){const r=await DEC.run({input_ids:new ort.Tensor('int64',BigInt64Array.from(ids.map(BigInt)),[1,ids.length]),encoder_hidden_states:h,use_cache_branch:new ort.Tensor('bool',Uint8Array.from([suite?1:0]),[1]),...mem});
 const L=r.logits,v=L.dims[2],l=L.data.slice((L.dims[1]-1)*v);let m=-1e9;for(let i=0;i<v;i++)if(l[i]>m)m=l[i];let s=0;for(let i=0;i<v;i++)s+=Math.exp(l[i]-m);s=m+Math.log(s);for(let i=0;i<v;i++)l[i]-=s;
 const q={};for(const n in mem)q[n]=suite&&n.includes('.encoder.')?mem[n]:r[n.replace('past_key_values','present')];return [l,q]}
const texte=T=>{let n=0;for(const i of T)n+=V.oct[i].length;const b=new Uint8Array(n);n=0;for(const i of T){b.set(V.oct[i],n);n+=V.oct[i].length}return new TextDecoder().decode(b)};
const tete=p=>[...(p?[V.prev,...p]:[]),V.sot,V.l[LANG],V.tr,V.nots];
const nrm=s=>s.normalize('NFKC').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652]/g,'').normalize('NFC');
async function ecrit(h,p,stop){let [l,m]=await pas(tete(p),vide(),false,h);const T=[],E=V.eot;for(let k=0;k<48;k++){for(const i of V.sup)l[i]=-1e9;if(!k)l[E]=l[220]=-1e9;let j=E;for(let i=0;i<=E;i++)if(l[i]>l[j])j=i;if(j===E)break;T.push(j);
  /* le modèle répète parfois la phrase : on garde la première */
  for(let n=3;n<=T.length>>1;n++)if(T.slice(-n).join()===T.slice(-2*n,-n).join()){return T.slice(0,-n)}
  if(stop&&k===11&&!stop.test(nrm(texte(T))))return null;
  [l,m]=await pas([j],m,true,h)}return T}
/* choix parmi une liste (codes de la marque) : le modèle ne peut écrire qu'un code qui existe */
const compact=s=>s.replace(/[\s.\-]/g,'');
async function choisit(h,pre,L){const E=V.eot;const FIN=[E,...V.fin];let [l,m]=await pas([...tete(V.p2[LANG]),...pre],vide(),false,h),B=[{t:'',s:0,l,m}];const R={};let best=-1e9;const ok=[...L];
 for(let k=0;k<12&&B.length;k++){const C=[];for(const b of B){if(L.has(b.t)){let f=0;for(const i of FIN)f+=Math.exp(b.l[i]);const s=b.s+Math.log(f);if(!(R[b.t]>=s))R[b.t]=s;if(s>best)best=s}
   const N=ok.filter(c=>c.startsWith(b.t)&&c.length>b.t.length);if(!N.length)continue;const A=new Set(N.flatMap(c=>{const r=c.slice(b.t.length);return [...Array(r.length).keys()].map(i=>r.slice(0,i+1))}));
   for(let i=0;i<E;i++){if(b.l[i]<-14)continue;const w=compact(V.maj[i]);if(w?A.has(w):V.maj[i]===' '||V.maj[i]==='-')C.push({t:b.t+w,s:b.s+b.l[i],i,m:b.m})}}
  C.sort((a,b)=>b.s-a.s);B=[];for(const c of C.slice(0,5)){if(c.s<best-3)continue;const [l2,m2]=await pas([c.i],c.m,true,h);B.push({t:c.t,s:c.s,l:l2,m:m2})}}
 return Object.entries(R).sort((a,b)=>b[1]-a[1]).slice(0,4)}
/* son -> 16 kHz, puis tranches de 32 ms ; une phrase va du début de la voix à 0,7 s de silence */
let RS={x:new Float32Array(0),p:0},BUF=new Float32Array(0),ST,CTX=new Float32Array(64),SEG=[],PRE=[],ON=false,SIL=0,FIR=null,FR=0;
function vers16k(a,sr){if(sr===SR)return a;if(FR!==sr){FR=sr;const c=7200/sr,N=47;FIR=[...Array(N).keys()].map(i=>{const n=i-(N-1)/2;return (n?Math.sin(2*Math.PI*c*n)/(Math.PI*n):2*c)*(.54-.46*Math.cos(2*Math.PI*i/(N-1)))});RS={x:new Float32Array(N),p:0}}
 const x=new Float32Array(RS.x.length+a.length);x.set(RS.x);x.set(a,RS.x.length);const N=FIR.length,q=sr/SR,O=[];let p=RS.p;for(;p+N+1<x.length;p+=q){const i=Math.floor(p),f=p-i;let u=0,v=0;for(let k=0;k<N;k++){u+=x[i+k]*FIR[k];v+=x[i+1+k]*FIR[k]}O.push(u+(v-u)*f)}
 const i=Math.floor(p);RS={x:x.slice(i),p:p-i};return Float32Array.from(O)}
const oubli=()=>{SEG=[];PRE=[];ON=false;SIL=0;BUF=new Float32Array(0);ST=null;CTX.fill(0)};
async function son(a,sr){if(SOURD||!DEC)return;const y=vers16k(a,sr),z=new Float32Array(BUF.length+y.length);z.set(BUF);z.set(y,BUF.length);let o=0;
 for(;o+512<=z.length;o+=512){const c=z.slice(o,o+512),i=new Float32Array(576);i.set(CTX);i.set(c,64);CTX=c.slice(448);if(!ST)ST=new ort.Tensor('float32',new Float32Array(256),[2,1,128]);
  const r=await VAD.run({input:new ort.Tensor('float32',i,[1,576]),state:ST,sr:new ort.Tensor('int64',BigInt64Array.from([16000n]),[])});ST=r.stateN;const p=r.output.data[0];
  if(!ON){PRE.push(c);if(PRE.length>12)PRE.shift();if(p>.5){ON=true;SIL=0;SEG=PRE;PRE=[];out({t:'voix',on:true})}}
  else{SEG.push(c);SIL=p<.35?SIL+1:0;if(SIL>=22||SEG.length>=340){const S=SEG;const n=S.length-SIL;oubli();out({t:'voix',on:false});if(n>=16){const w=new Float32Array(S.length*512);S.forEach((x,k)=>w.set(x,k*512));await phrase(w.subarray(0,Math.min(w.length,(n+8)*512)))}BUF=new Float32Array(0);return}}}
 BUF=z.slice(o)}
async function phrase(w){const t0=Date.now();const h=(await ENC.run({input_features:spectre(w)})).last_hidden_state,t1=Date.now(),stop=!LIB&&PH?new RegExp(PH):null,T=await ecrit(h,LIB==='dictee'?null:V.p1[LANG],stop);
 if(!T)return;DER={h,T};out({t:'txt',x:texte(T).trim(),ms:[t1-t0,Date.now()-t1],s:w.length/SR})}
let DER=null;
/* idx : place, dans le texte écrit, où commence le code */
async function choix(m){if(!DER)return out({t:'choix',n:m.n,r:[]});const {h,T}=DER;let k=0;while(k<T.length&&texte(T.slice(0,k)).trimStart().length<m.idx)k++;out({t:'choix',n:m.n,r:await choisit(h,T.slice(0,k),new Set(m.L))})}
/* marque non reconnue dans le texte : on la cherche dans le son, parmi les marques de l'appli */
async function marque(m){const R={};if(DER)for(const p of V.deb[LANG])for(const [b,s] of await choisit(DER.h,p,new Set(m.L)))if(!(R[b]>=s))R[b]=s;out({t:'choix',n:m.n,r:Object.entries(R).sort((a,b)=>b[1]-a[1]).slice(0,4)})}
const FAIT={init,son:m=>son(m.a,m.sr),mode(m){if(m.lang)LANG=V&&!V.l[m.lang]?'en':m.lang;if(m.ph!==undefined)PH=m.ph;if(m.lib!==undefined)LIB=m.lib},sourd(m){SOURD=m.v;oubli()},choix,marque};
let ATT=0;onmessage=e=>{const m=e.data;if(m.t==='sourd'){SOURD=m.v}if(m.t==='mode'&&m.lib!==undefined)LIB=m.lib;
 /* téléphone lent : on ne laisse pas s'empiler plus de 15 s de son */
 if(m.t==='son'){if(SOURD||ATT>15)return;ATT+=m.a.length/m.sr}
 FILE=FILE.then(async()=>{if(m.t==='son')ATT-=m.a.length/m.sr;await FAIT[m.t](m)}).catch(x=>out({t:'err',m:String(x&&x.message||x),de:m.t}))};
