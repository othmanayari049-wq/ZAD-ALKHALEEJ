"""Fill every number in main.src.tex from the result files."""
import json,re
W=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)));J=lambda n:json.load(open(f'{W}/out/{n}.json'))
MA,EX,SE,SO,BO,MO,OR,FZ=map(J,('main','extra','sens','stockouts','bound','more','orders','frozen'))
p=lambda e,n:MA['policies'][f'{e}|{n}'];c=lambda e,n:MA['contrasts'][f'{e}|{n}'];cur=lambda k:next(q for q in EX['curve'] if q['k']==k);FL=EX['fluid'];fl=lambda k:next(q for q in FL if q['kap']==k);rs=lambda r:next(q for q in EX['reserve'] if q['r']==r);sn=lambda n:next(s for s in SE if s['name']==n)['env'];fq=lambda m:next(q for q in EX['freq'] if q['m']==m)
relci=J('relci');FD=J('figdata');CS=J('cases');cut=lambda k,x:FD['cuts'][k][round(100*x)]
iv=lambda v,d=2:f"${v[0]:+.{d}f}$ [${v[1]:.{d}f}$, ${v[2]:.{d}f}$]"
EN=dict(N='No disruption',L='One firm hit',C='All firms hit');R=[]
CN=['ordering','sharing, no safety stock','sharing, tuned safety stock','re-optimised design'];CL=['Tuned safety stock against none','Sharing, no safety stock','Sharing, tuned safety stock','Sharing, stock tuned again']
T='\\begin{tabular}{@{}llcrr@{}}\\toprule\nEnvironment & Comparison & Change in cost & Relative & Lost sales\\\\\\midrule\n'
for e in 'NLC':
    for i,(n,l) in enumerate(zip(CN,CL)):q=c(e,n);T+=f"{EN[e] if i==0 else ''} & {l} & {iv(q['cost'])} & ${q['rel']:.0f}$\\% & ${q['lost'][0]:+.2f}$\\\\\n".replace('$-0$','$0$')
    T+='\\midrule\n' if e!='C' else '\\bottomrule\\end{tabular}'
T_main=T.replace('+0.','+0.')
F=EX['firm'];T='\\begin{tabular}{@{}lrrrrrr@{}}\\toprule\n & \\multicolumn{2}{c}{Firm that is hit} & \\multicolumn{2}{c}{Its partners} & \\multicolumn{2}{c}{Normal year, all firms}\\\\\nPremium & Change & Worse off & Change & Worse off & Change & Worse off\\\\\\midrule\n'
for x in('0','0.05','0.1','0.2','0.3'):
    a,b=F['L|'+x],F['N|'+x];T+=f"{100*float(x):.0f}\\% & ${a['hit_mean']:.2f}$ & {100*a['hit_worse']:.0f}\\% & ${a['oth_mean']:.2f}$ & {100*a['oth_worse']:.0f}\\% & ${b['all_mean']:.2f}$ & {100*b['all_worse']:.0f}\\%\\\\\n"
T_firm=T+'\\bottomrule\\end{tabular}'
T='\\begin{tabular}{@{}lccccccc@{}}\\toprule\n & \\multicolumn{2}{c}{Chance in a year, \\%} & \\multicolumn{2}{c}{Days of stock} & \\multicolumn{2}{c}{Expected cost, \\%} & \\\\\nRate & One firm & All firms & Alone & Sharing & Alone & Sharing & Difference\\\\\\midrule\n'
for q in EX['freq']:T+=f"{'None' if q['m']==0 else 'Observed for ports' if q['m']==1 else str(q['m'])+' times observed'} & {100*q['pL']:.0f} & {100*q['pC']:.0f} & {q['stock0']:.1f} & {q['stock1']:.1f} & {q['cost0']:.2f} & {q['cost1']:.2f} & {iv(q['d'])}\\\\\n"
T_freq=T+'\\bottomrule\\end{tabular}'
SH=J('short');FI,SV,PS,PI=J('firms'),J('sourced'),J('premium_sourced'),J('paths_info');fm=FI['main'];pc=lambda v,d=0:f"{100*v:.{d}f}";ci=lambda v:f"{100*v[0]:.0f}\\% [{100*v[1]:.0f}, {100*v[2]:.0f}]";sr=lambda k,e:SV[k]['env'][e]
T='\\begin{tabular}{@{}llrrrr@{}}\\toprule\nValues & Environment & Alone & Sharing & Change in cost & Relative\\\\\\midrule\n'
for k,l in(('base','Assumed'),('sourced','From sources'),('stock27','From sources,')):
    for i,(e,n) in enumerate((('N','No disruption'),('L','One firm hit'),('C','All firms hit'),('R','Real importers'))):v=sr(k,e);T+=f"{l if i==0 else '27 days of stock' if (k=='stock27' and i==1) else ''} & {n} & {v['base']:.2f} & {v['share']:.2f} & {iv(v['d'])} & ${v['rel']:.0f}$\\%\\\\\n"
    T+='\\midrule\n' if k!='stock27' else '\\bottomrule\\end{tabular}'
T_src=T
s=open(W+'/paper/main.src.tex').read().replace('<<len>>',str(MO['items']))
s=re.sub(r'<<(.+?)>>',lambda m:eval('f"""{'+m.group(1)+'}"""'),s);open(W+'/paper/main.tex','w').write(s);open(W+'/paper/blinded.tex','w').write('\\def\\BLIND{1}\\input{main.tex}\n')
