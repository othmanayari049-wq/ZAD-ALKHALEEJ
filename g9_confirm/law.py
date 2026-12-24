"""Independent implementation of the G1 scenario law (NumPy PCG64). Does not import or call generate.mjs."""
import numpy as np
FAM=[('normal',.20),('local_B',.20),('temporary',.20),('prolonged',.15),('demand_surge',.15),('market_wide',.10)]
def sample(n,seed,prefix):
    ss=np.random.SeedSequence(seed).spawn(n);out=[]
    for j in range(n):
        g=np.random.Generator(np.random.PCG64(ss[j]));f=FAM[g.choice(6,p=[p for _,p in FAM])][0]
        onset=int(g.integers(3,11));dur=0 if f=='normal' else int(g.integers(5,25));end=min(30,onset+dur-1);sev=int(g.integers(0,2));days=[]
        for t in range(1,31):
            z=lambda:int(g.integers(-25,26)+g.integers(-25,26))
            d=reg=alt=em=price=bd=ba=tr=1000;rd=ad=ed=0;pd=[1000]*5
            if f!='normal' and onset<=t<=end:
                if f=='local_B':bd,ba,price=(1270,250,1080) if sev else (1180,500,1080)
                elif f=='temporary':d,reg,alt,price,rd=1080,(420 if sev else 620),920,1150,3
                elif f=='prolonged':d,reg,alt,em,price,rd,ad=1110,(250 if sev else 430),780,900,1230,6,2
                elif f=='demand_surge':d,price,pd=(1450 if sev else 1280),1140,[1100,1050,1080,1120,1180]
                else:d,reg,alt,em,price,rd,ad,ed,tr=(1280,120,360,480,1450,8,4,2,700) if sev else (1180,280,520,650,1450,8,4,2,700)
            c=lambda v,a,b:max(a,min(b,v+z()))
            days.append([t,c(d,500,1800),c(reg,0,1100),c(alt,0,1100),c(em,0,1100),c(price,900,1800),rd,ad,ed,c(bd,700,1600),c(ba,0,1100),tr,*[c(v,800,1450) for v in pd],f'{prefix}{j+1:04}_{t}'])
        out.append(dict(meta=dict(id=f'{prefix}{j+1:04}',split='confirmation',family=f,probability=1/n,onset=onset,end=end,variant=sev),days=days))
    return out
