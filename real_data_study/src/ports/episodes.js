// Runs on W = {ISO3: {pc:[weekly cargo calls], ic:[weekly non-tanker import tonnes]}}
function med(a){const b=[...a].sort((x,y)=>x-y),n=b.length;return n%2?b[(n-1)/2]:(b[n/2-1]+b[n/2])/2;}
function episodes(W,o){const E=[];let kept=0;
 for(const c of Object.keys(W).sort()){const y=W[c][o.m],n=y.length; if(med(W[c].pc)<o.min) continue; kept++;
  let t=40; while(t<n-1){const lo=Math.max(0,t-56),h=y.slice(lo,t-4); if(h.length<40){t++;continue;}
   const b=med(h); const g=u=>u>=53?(y[u-53]+y[u-52]+y[u-51])/3:Infinity;
   const low=u=>y[u]<o.on*b&&y[u]<o.on*g(u);
   if(b>0&&low(t)&&low(t+1)){let e=t+2; while(e<n-1&&!(y[e]>=o.off*b&&y[e+1]>=o.off*b)) e++;
     const cens=e>=n-1; if(cens) e=n; E.push({c,s:t,d:e-t,x:cens?1:0,b,p:y.slice(t,Math.min(n,e)).map(v=>Math.round(100*v/b))}); t=e+1;}
   else t++;}}
 return {E,kept};}
