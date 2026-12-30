"""Independent rebuild of BEST-OF.md with pandas, scipy and arch; it shares no code
with the JavaScript version. Run: python scripts/bestof_verify.py <first date in Test 2>"""
import numpy as np,pandas as pd,warnings,sys
from scipy.optimize import minimize
from arch import arch_model
warnings.filterwarnings('ignore')
E='SPY QQQ IWM EFA EEM TLT GLD XLE XLF XLK XLV VNQ'.split()
d={s:pd.read_csv(f'data/total/{s}.csv',index_col=0,parse_dates=True) for s in E}
R=pd.DataFrame({s:(x.close+x.dividend)/x.close.shift()-1 for s,x in d.items()}).fillna(0); ix=R.index
b=pd.read_csv('data/total/TBILL.csv',index_col=0,parse_dates=True).rate/100
gap=pd.Series(ix,index=ix).diff().dt.days
rf=(b.reindex(b.index.union(ix)).ffill().shift(1).reindex(ix)*gap/365).fillna(0)
X=R.sub(rf,axis=0); m=pd.Series(ix.to_period('M'),index=ix); new=(m!=m.shift()).values
def ms(A):
    mu=A.mean().values*252; C=A.cov().values*252
    if mu.max()<=0: return np.zeros(12)
    best=None
    for x0 in (np.ones(12)/12,np.eye(12)[mu.argmax()]*.9+.1/12):
        o=minimize(lambda w:-(w@mu)/np.sqrt(w@C@w),x0,bounds=[(0,1)]*12,constraints={'type':'eq','fun':lambda w:w.sum()-1},options={'maxiter':500,'ftol':1e-12})
        if best is None or o.fun<best.fun: best=o
    return best.x
def sim(r,dec,cost,start,spread=0):
    w=np.zeros(r.shape[1]); out=np.zeros(len(r)); v=r.values; c=rf.values
    for i in range(start,len(r)):
        t=dec(i); fee=0
        if t is not None: fee=np.abs(t-w)@cost; w=t.copy()
        g=c[i]+w@(v[i]-c[i])-max(0,w.sum()-1)*spread-fee
        out[i]=g; w=w*(1+v[i])/(1+g)
    return pd.Series(out,index=r.index)
etf=sim(R,lambda i: ms(X.iloc[i-253:i-1]) if i==254 or new[i] else None,np.full(12,.001),254)
def st(r,a,z):
    r=r[a:z]; e=r-rf[r.index]; q=(1+r).cumprod(); return f'{q.iloc[-1]**(252/len(r))-1:+.3%} sharpe {e.mean()/e.std()*252**.5:.3f} dd {(q/q.cummax().clip(lower=1)-1).min():.3%}'
print('ETF unseen',st(etf,'2005-12-01','2016-12-23'),'| later',st(etf,'2016-12-24','2099'))
B=pd.concat([pd.read_csv(f,index_col=0,parse_dates=True).close for f in('data/history/BTC-USD.csv','data/BTC-USD.csv')]); B=B[~B.index.duplicated()].sort_index()
on=(B>B.rolling(200).mean()).shift(2).fillna(False).astype(float)
rb=b.reindex(b.index.union(B.index)).ffill().shift(1).reindex(B.index)/365
bt=on*B.pct_change()+(1-on)*rb-on.diff().abs().fillna(0)*.0025
L=[]
for k in('BTC','ETH'):
    f=pd.read_csv(f'data/funding/{k}.csv'); f.index=pd.to_datetime(f.time,format='%Y-%m-%dT%H')
    e=f[f.index.hour==0]; day=(f.index-pd.Timedelta('1ns')).floor('D'); F=f.funding_1h.groupby(day).sum()
    rat=e['index']/e.perp; L.append(pd.Series((rat/rat.shift()-1).values,index=e.index-pd.Timedelta('1D')).add(F).dropna())
ca=sum(L)/2
def onto(s):
    cs=np.log1p(s).cumsum().reindex(ix); return np.expm1(cs.diff())
P=pd.DataFrame({'etf':etf,'btc':onto(bt),'carry':onto(ca)})
s0=P.dropna().index[0]; s0=ix.get_loc(s0); st0=ix.get_loc(pd.Timestamp(sys.argv[1])); P=P[:P.dropna().index[-1]]
def mix(i):
    v=P.iloc[i-91:i-1].std().values; w=(1/v)/(1/v).sum()
    for _ in range(3):
        over=[k for k in(1,2) if w[k]>.25+1e-12]
        for k in over: w[k]=.25
        fixed=[k for k in(1,2) if abs(w[k]-.25)<1e-12]; free=[k for k in range(3) if k not in fixed]
        w[free]=(1-.25*len(fixed))*(1/v[free])/(1/v[free]).sum()
    return w
cost=np.array([.001,.0025,.0035])
def lev(i,T):
    w=mix(i); past=(P.iloc[max(s0,i-757):i-1]@w)*100
    h=arch_model(past,mean='Zero',vol='GARCH',p=1,q=1,rescale=False).fit(disp='off').forecast(horizon=5).variance.values[-1].mean()
    return w*min(4,T/(np.sqrt(h*252)/100))
N=len(P); rr=rf; 
for n,f in(('plain',mix),('20%',lambda i:lev(i,.2)),('30%',lambda i:lev(i,.3))):
    x=sim(P,lambda i: f(i) if i==st0 or new[i] else None,cost,st0,.015/252); print(n,st(x,ix[st0],'2099'))
