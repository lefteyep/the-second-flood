(()=>{ const N=[], w=probe.arena.welt; w.updateMatrixWorld(true); w.traverse(o=>{ if(o.isInstancedMesh&&/^Klippe/.test(o.name)) N.push(o); });
const M=N[0].matrixWorld.constructor, out=[], D=.25, NQ=13;
for(const [a,b] of [[-.42,1.5],[-.11,2.1],[.33,1.7],[-.27,1.9],[.12,1.4],[.45,1.6]]){ const m=a>0?Math.PI+a:Math.PI*1.5+a, sn=Math.sin(m), cs=Math.cos(m), nr=64, G=Array.from({length:NQ},()=>new Float32Array(nr).fill(-99)), W=b*1.5;
 const put=(r,q,Y)=>{ const c=Math.floor((r-31)/D), d=Math.round((q/W*.5+.5)*(NQ-1)); if(c>=0&&c<nr&&d>=0&&d<NQ&&Y>G[d][c]) G[d][c]=Y; };
 for(const o of N){ const mm=new M(), g=o.geometry, P=g.attributes.position, I=g.index.array; for(let j=0;j<o.count;j++){ o.getMatrixAt(j,mm); mm.premultiply(o.matrixWorld); const e=mm.elements, R=e[12]*sn+e[14]*cs, q=e[12]*cs-e[14]*sn; if(R<26||R>54||Math.abs(q)>9) continue;
  const n=P.count, X=new Float32Array(n),Y=new Float32Array(n),Z=new Float32Array(n); for(let z=0;z<n;z++){ const x=P.getX(z),y=P.getY(z),zz=P.getZ(z), wx=e[0]*x+e[4]*y+e[8]*zz+e[12], wz=e[2]*x+e[6]*y+e[10]*zz+e[14]; Y[z]=e[1]*x+e[5]*y+e[9]*zz+e[13]; X[z]=wx*sn+wz*cs; Z[z]=wx*cs-wz*sn; }
  for(let t=0;t<I.length;t+=3){ const A=I[t],B=I[t+1],C=I[t+2]; if(Math.min(Math.abs(Z[A]),Math.abs(Z[B]),Math.abs(Z[C]))>W+.6) continue; for(let u=0;u<=4;u++)for(let v=0;v<=4-u;v++){ const p=u/4,q2=v/4,s=1-p-q2; put(X[A]*s+X[B]*p+X[C]*q2, Z[A]*s+Z[B]*p+Z[C]*q2, Y[A]*s+Y[B]*p+Y[C]*q2); } } } }
 out.push({a,b,G:G.map(z=>[...z].map(x=>+x.toFixed(2)))}); } return out; })()
