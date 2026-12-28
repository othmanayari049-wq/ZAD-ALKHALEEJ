"""Second, separately written count of the importer results (plain loops over dictionaries, no shared code with firms.py)."""
import glob,re,os,json,statistics as st,collections
import pyarrow.parquet as pq
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=collections.defaultdict(float);months=set()
P=set(re.findall(r"\d{4}\.\d\d\.\d\d",open(W+'/PROTOCOL.md').read().split('Products, main set')[1].split('Check: every')[0]))
for f in glob.glob(W+'/raw/co/arca/food_*.parquet'):
    m=int(f[-14:-8]);
    if m<201810:continue
    months.add(m);t=pq.read_table(f,columns=['ncm','importador','valor_item_usd']).to_pydict()
    for n,i,v in zip(t['ncm'],t['importador'],t['valor_item_usd']):
        if n[:10] in P and v and v>0:R[n[:10],' '.join(re.sub('[^A-Z0-9 ]','',i.upper()).split()),m]+=v
seq=[y*100+k for y in range(2018,2027) for k in range(1,13) if 201810<=y*100+k<=202608];firms=collections.defaultdict(set)
for p,f,_ in R:firms[p].add(f)
def base(p,f,t):
    w=[R.get((p,f,m),0.) for m in seq[t-12:t] if m in months];return (sum(w)/len(w),sum(x>0 for x in w)>=len(w)-2)
def two(p,f,s):
    w=[R.get((p,f,m),0.) for m in seq[s:s+2] if m in months];return sum(w)/len(w) if w and s+2<=len(seq) else None
ev=[];years=0
for p in P:
    until={}
    for t in range(12,seq.index(202508)+1):
        U={f:base(p,f,t) for f in firms[p]};G={f:u for f,(u,r) in U.items() if r}
        if len(G)<3:continue
        for f,u in G.items():
            a=two(p,f,t)
            if a is None or until.get(f,0)>t:continue
            years+=1
            if a<.5*u:
                back=next((s for s in range(t+1,t+13) if s+2<=len(seq) and (two(p,f,s) or 0)>=.75*u),None);until[f]=back or 10**6
                if back:o=[(two(p,g,t),G[g]) for g in G if g!=f];tot=sum(x[1] for x in o);ev.append((sum(x[0] for x in o)/tot,(u-a)/tot,back-t))
r=dict(events=len(ev),firm_months=years,others80=sum(e[0]>=.8 for e in ev)/len(ev),others_med=st.median(e[0] for e in ev),need20=sum(e[1]<=.2 for e in ev)/len(ev),need50=sum(e[1]<=.5 for e in ev)/len(ev));M=json.load(open(W+'/out/firms.json'))['main']
for k,v in r.items():
    m=M[k][0] if isinstance(M[k],list) else M[k];print(k,v,m,'ok' if abs(v-m)<1e-9 else 'DIFFERENT')
