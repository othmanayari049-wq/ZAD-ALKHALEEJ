window.PT4=(()=>{
let sd=77;const rnd=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const rn=()=>Math.sqrt(-2*Math.log(rnd()+1e-300))*Math.cos(2*Math.PI*rnd()),mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
const md=a=>{const b=[...a].sort((x,y)=>x-y),n=b.length;return n?(n%2?b[(n-1)/2]:(b[n/2-1]+b[n/2])/2):NaN;};
// baselines once per series, then episodes for any z
function base(y){const n=y.length,b=Array(n).fill(NaN);const w=[];const ins=v=>{let l=0,h=w.length;while(l<h){const m=l+h>>1;w[m]<v?l=m+1:h=m;}w.splice(l,0,v);};const del=v=>{let l=0,h=w.length;while(l<h){const m=l+h>>1;w[m]<v?l=m+1:h=m;}w.splice(l,1);};
 for(let t=0;t<n;t++){if(t-5>=0)ins(y[t-5]);if(t-57>=0)del(y[t-57]);const k=w.length;if(k>=40)b[t]=k%2?w[(k-1)/2]:(w[k/2-1]+w[k/2])/2;}return b;}
function eps(c,y,b,on,off=.85){const n=y.length,E=[];const g=u=>u>=53?(y[u-53]+y[u-52]+y[u-51])/3:Infinity;let t=40;while(t<n-1){const B=b[t];if(!(B>0)){t++;continue;}const low=u=>y[u]<on*B&&y[u]<on*g(u);if(low(t)&&low(t+1)){let e=t+2;while(e<n-1&&!(y[e]>=off*B&&y[e+1]>=off*B))e++;const x=e>=n-1;if(x)e=n;if(t>=53)E.push({c,s:t,d:e-t,x:x?1:0,p:y.slice(t,e).map(v=>Math.round(100*v/B))});t=e+1;}else t++;}return E;}
function model(y,E0){const n=y.length,q=Array(n).fill(true);for(const e of E0)for(let t=Math.max(0,e.s-8);t<Math.min(n,e.s+e.d+8);t++)q[t]=false;let idx=[...Array(n).keys()].filter(t=>q[t]);if(idx.length<80)return null;
 const lev=[...Array(n).keys()].map(t=>{let h=26,w=[];while(w.length<20&&h<500){w=[];for(let u=Math.max(0,t-h);u<=Math.min(n-1,t+h);u++)if(q[u])w.push(y[u]);h+=13;}return md(w);});
 const sr=Array(52).fill(0).map((_,k)=>{const v=idx.filter(t=>t%52===k).map(t=>y[t]/Math.max(lev[t],1));return v.length>=2?md(v):1;}),ss=sr.map((_,k)=>(sr[(k+51)%52]+sr[k]+sr[(k+1)%52])/3);
 const m=lev.map((l,t)=>Math.max(l*ss[t%52],.5)),r=y.map((v,t)=>Math.log((v+.5)/(m[t]+.5)));const rq=idx.map(t=>r[t]),mu=mean(rq),v=mean(rq.map(x=>(x-mu)**2)),pr=idx.filter(t=>q[t+1]).map(t=>(r[t]-mu)*(r[t+1]-mu)),ph=Math.max(0,Math.min(.95,mean(pr)/v));const ma=md(r),sB=Math.max(Math.sqrt(v),1.4826*md(r.map(x=>Math.abs(x-ma))));
 const st=idx.filter(t=>t+7<n&&[1,2,3,4,5,6,7].every(j=>q[t+j]));return{m,sA:Math.sqrt(v),sB,ph,r,mu,st:st.length>10?st:null,idx};}
function sim(M,k){if(k==='C'){const o=[];while(o.length<M.m.length){if(M.st){const a=M.st[Math.floor(rnd()*M.st.length)];for(let j=0;j<8;j++)o.push(M.r[a+j]);}else o.push(M.r[M.idx[Math.floor(rnd()*M.idx.length)]]);}return M.m.map((m,t)=>Math.max(0,Math.round((m+.5)*Math.exp(o[t])-.5)));}
 const s=k==='A'?M.sA:M.sB;let e=s*rn();const q=s*Math.sqrt(1-M.ph**2);return M.m.map(m=>{const y=Math.max(0,Math.round((m+.5)*Math.exp(e)-.5));e=M.ph*e+q*rn();return y;});}
function setup(WP,min=20){const P={};for(const c in WP){const y=WP[c].pc;if(md(y)<min)continue;const b=base(y);const E0=[];/*all episodes incl. early, z=0*/{const n=y.length;let t=40;const g=u=>u>=53?(y[u-53]+y[u-52]+y[u-51])/3:Infinity;while(t<n-1){const B=b[t];if(B>0&&[t,t+1].every(u=>y[u]<.75*B&&y[u]<.75*g(u))){let e=t+2;while(e<n-1&&!(y[e]>=.85*B&&y[e+1]>=.85*B))e++;if(e>=n-1)e=n;E0.push({s:t,d:e-t});t=e+1;}else t++;}}
  const M=model(y,E0);P[c]={y,b,M,sB:M?M.sB:.5};}return P;}
const thr=(p,z)=>Math.min(.75,Math.exp(-z*p.sB));
const real=(P,z)=>Object.keys(P).flatMap(c=>eps(c,P[c].y,P[c].b,thr(P[c],z)));
function world(P,k,zs){const o=zs.map(()=>[0,0,0]);for(const c in P){const p=P[c];if(!p.M)continue;const y=sim(p.M,k),b=base(y);zs.forEach((z,i)=>{for(const e of eps(c,y,b,thr(p,z))){o[i][0]++;if(e.d>=8)o[i][1]++;if(e.d>=13)o[i][2]++;}});}return o;}
return{setup,real,world,md,mean};})();
