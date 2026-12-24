"""Portfolio risk and exposure analysis."""

import math
from statistics import mean, stdev

CAP=100_000_000

MODELS=('xgb','logit','rf','avg')

def check(ok,msg):
    if not ok: raise ValueError(msg)

def simulate(data,m,bp):
    dates,syms,signals,prices=data
    check(bool(dates), 'Empty calendar')
    check(bool(syms), 'Empty universe')
    check(len(set(syms)) == len(syms), 'Duplicate symbols')
    check(math.isfinite(bp) and 0 <= bp < 20000, 'Invalid cost')
    cash={(s,j):CAP/(len(syms)*5) for s in syms for j in range(5)}
    pos={}
    fee=bp/20000
    high=CAP
    costs=trades=0
    worst=0
    curve=[]
    for i,t in enumerate(dates):
        for s,p in signals.get(i,[]):
            if m!='always' and p[m]<.5:continue
            k=(s,i%5)
            check(k not in pos,'중복 배정')
            op=prices[t,s][0]
            qty=math.floor(cash[k]/(op*(1+fee)))
            if not qty:continue
            cash[k]-=qty*op*(1+fee)
            costs+=qty*op*fee
            pos[k]=(qty,i+4)
            trades+=1
        for k,(qty,end) in list(pos.items()):
            if end==i:
                value=qty*prices[t,k[0]][1]
                cash[k]+=value*(1-fee)
                costs+=value*fee
                del pos[k]
        check(min(cash.values())>=-1e-6,'현금 초과')
        nav=sum(cash.values())+sum(qty*prices[t,k[0]][1] for k,(qty,_) in pos.items())
        high=max(high,nav)
        dd=nav/high-1
        worst=min(dd,worst)
        curve.append([m,bp,t,nav,dd,len(pos),nav-sum(cash.values())])
    check(not pos,'잔여 보유')
    return [m,bp,trades,nav,nav/CAP-1,worst,costs],curve

def blend(base,w):
    return [(CAP+w*(v-CAP),w*stock) for v,stock in base]

def exposure(path):
    return mean(s/v for v,s in path)

def match(base,target):
    low,high=0.,1.
    check(0<=target<=exposure(base),'비중 범위')
    for _ in range(42):
        mid=(low+high)/2
        if exposure(blend(base,mid))<target:low=mid
        else:high=mid
    return high,blend(base,high)

def stats(path, window=None):
    """Risk metrics including the initial capital."""

    if not path:
        raise ValueError("Empty NAV path")

    nav = [v for v, stock in path]

    if any(not math.isfinite(v) or v <= 0 for v in nav):
        raise ValueError("Invalid NAV")

    full_nav = [CAP] + nav

    returns = [
        b / a - 1
        for a, b in zip(full_nav, full_nav[1:])
    ]

    vol = (
        stdev(returns) * math.sqrt(252)
        if len(returns) > 1 else 0.0
    )

    peak_value = CAP
    peak_index = -1
    worst = 0.0
    pair = (0, 0)

    for i, v in enumerate(nav):
        if v > peak_value:
            peak_value = v
            peak_index = i

        dd = v / peak_value - 1

        if dd < worst:
            worst = dd
            pair = (peak_index, i)

    a, b = window if window is not None else pair

    def value_at(i):
        if i == -1:
            return CAP
        if not 0 <= i < len(nav):
            raise ValueError("Invalid window index")
        return nav[i]

    stress_return = value_at(b) / value_at(a) - 1

    sharpe = 252 * mean(returns) / vol if vol else 0.0

    return [
        exposure(path),
        nav[-1] / CAP - 1,
        vol,
        sharpe,
        worst,
        stress_return,
    ], pair
