// Daily inventory simulation of n independent distributors selling one product. Units: product units; costs computed outside.
// Order of events each day: arrivals, demand, transfers, regular order, emergency order, stock count.
#include <string.h>
#include <math.h>
#define NM 12
#define TM 900
typedef struct{int n,T,warm,L,Lt,mode,share,em;double B,kap,a,r,ph,ecap;}P;
// mode 0: order up to F + B days; 1: order up to F + B*G; 2: rolling plan: order what the projected stock at the end of the lead time lacks, plus safety stock B*G
// Wd: same-weekday mean of the last 8 weeks. D,F,A,G: [firm][day] demand, forecast of demand over the next L days, average daily demand, spread of forecast error
// cap: [firm][day] supply as a multiple of normal need, <0 = undisturbed. day index 0 = start of warm-up
// out: per firm 8 values: demand, lost, stock-days, sent, received, emergency units, lost while a partner had spare stock, stockout days
void sim(const P*p,const double*D,const double*F,const double*Wd,const double*A,const double*G,const double*cap,double*out,double*daily){
  int n=p->n,T=p->T;static __thread double arr[NM][TM+80],tr[NM][TM+80],em[NM][TM+80];double I[NM],pipe[NM],mu[NM];
  memset(out,0,sizeof(double)*8*n);
  for(int i=0;i<n;i++){memset(arr[i],0,sizeof arr[i]);memset(tr[i],0,sizeof tr[i]);memset(em[i],0,sizeof em[i]);
    double S=F[i*T]+(p->mode?p->B*G[i*T]:p->B*A[i*T]);I[i]=S;pipe[i]=0;mu[i]=A[i*T];}
  for(int t=0;t<T;t++){int on=t>=p->warm;double lost[NM],sent[NM]={0};int rec[NM]={0};double tl=0;
    for(int i=0;i<n;i++){I[i]+=arr[i][t]+tr[i][t]+em[i][t];pipe[i]-=arr[i][t]+tr[i][t]+em[i][t];
      double d=D[i*T+t],q=d<I[i]?d:I[i];I[i]-=q;lost[i]=d-q;}
    double cv=0;for(int i=0;i<n;i++)tl+=lost[i];
    if(on&&tl>0){for(int i=0;i<n;i++)if(lost[i]>0){double o=0;for(int j=0;j<n;j++)if(j!=i){double s=I[j]-p->r*A[j*T+t];if(s>0)o+=s;}out[i*8+6]+=o<lost[i]?o:lost[i];}}
    if(p->share==2&&tl>0){double ts=0;for(int i=0;i<n;i++)ts+=I[i];if(ts>0){double m=tl<ts?tl:ts;for(int i=0;i<n;i++){double g=m*I[i]/ts;I[i]-=g;if(on)out[i*8+3]+=g;double b=m*lost[i]/tl;lost[i]-=b;if(on)out[i*8+4]+=b;}}}
    for(int i=0;i<n;i++)if(on){out[i*8]+=D[i*T+t];out[i*8+1]+=lost[i];if(lost[i]>1e-9)out[i*8+7]+=1;}
    if(p->share==1){int ord[NM];double c[NM];for(int i=0;i<n;i++){double in=0;for(int s=1;s<=p->Lt;s++)in+=arr[i][t+s]+tr[i][t+s]+em[i][t+s];c[i]=(I[i]+in)/(A[i*T+t]+1e-9);ord[i]=i;}
      for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)if(c[ord[y]]<c[ord[x]]){int z=ord[x];ord[x]=ord[y];ord[y]=z;}
      for(int x=0;x<n;x++){int j=ord[x];double need=(p->a+p->Lt)*A[j*T+t]-c[j]*A[j*T+t];if(need<=0||sent[j]>0)continue;
        for(int y=n-1;y>=0&&need>1e-9;y--){int i=ord[y];if(i==j||rec[i])continue;double sp=I[i]-p->r*A[i*T+t];if(sp<=0||lost[i]>1e-9)continue;
          double q=sp<need?sp:need;I[i]-=q;sent[i]+=q;tr[j][t+p->Lt]+=q;pipe[j]+=q;rec[j]=1;need-=q;if(on){out[i*8+3]+=q;out[j*8+4]+=q;}}}}
    for(int i=0;i<n;i++){double c=cap[i*T+t],a=A[i*T+t];if(c<0)mu[i]=a;double S=F[i*T+t]+(p->mode?p->B*G[i*T+t]:p->B*a);
      double q=S-I[i]-pipe[i];
      if(p->mode==2&&t>=7){double x=I[i],f=0;for(int s=1;s<=p->L;s++){f=Wd[i*T+t+s-7*((s+6)/7)];x+=arr[i][t+s]+tr[i][t+s]+em[i][t+s];if(s<p->L){x-=f;if(x<0)x=0;}}q=f+p->B*G[i*T+t]-x;}
      double mx=(c<0?p->kap*a:c*mu[i]);if(q>mx)q=mx;if(q>0){arr[i][t+p->L]+=q;pipe[i]+=q;}
      if(p->em){double nr=I[i];for(int s=1;s<=2;s++)nr+=arr[i][t+s]+tr[i][t+s]+em[i][t+s];double e=(2+p->ph)*a-nr;if(e>p->ecap*a)e=p->ecap*a;if(e>0){em[i][t+2]+=e;pipe[i]+=e;if(on)out[i*8+5]+=e;}}
      if(on){double w=I[i];for(int s=1;s<=p->Lt;s++)w+=tr[i][t+s];out[i*8+2]+=w;}
      if(daily){daily[(i*T+t)*2]=I[i];daily[(i*T+t)*2+1]=lost[i];}}
  }}
void many(int R,const P*p,const int*off,const int*ns,const double*D,const double*F,const double*Wd,const double*A,const double*G,const double*cap,double*out){
  for(int k=0;k<R;k++){P q=*p;q.n=ns[k];int o=off[k];sim(&q,D+o,F+o,Wd+o,A+o,G+o,cap+o,out+k*8*10,0);}}
