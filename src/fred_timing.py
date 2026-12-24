"""Point-in-time macroeconomic vintage alignment."""

from datetime import date, timedelta
from decimal import Decimal
import heapq
from collections import Counter

BOUND={'2019-01-01','2022-01-01','2025-01-01'}

def align(rows,days):
    c=Counter()
    events=[]
    prior={}
    for obs,start,end,raw in sorted(rows):
        d,a,b=map(date.fromisoformat,(obs,start,end))
        if b<a:raise ValueError('역전 구간 '+obs)
        if d in prior and prior[d][0]>=a:
            raise ValueError('중복 구간 '+obs)
        v=None if raw=='.' else Decimal(raw)
        if v is not None:
            if not v.is_finite():raise ValueError('비정상 값')
            if d in prior and prior[d][1] is not None:
                last,old=prior[d]
                key='changed' if v!=old else 'same'
                c[key]+=1
                if start in BOUND and (a-last).days==1:
                    c['boundary_'+key]+=1
            events.append((max(d,a),-d.toordinal(),a,b,raw))
        prior[d]=(b,v if v is not None else prior.get(d,(None,None))[1])
    events.sort()
    heap=[]
    i=0
    out=[]
    for day in sorted(days):
        cutoff=day-timedelta(days=2)
        while i<len(events) and events[i][0]<=cutoff:
            heapq.heappush(heap,events[i][1:])
            i+=1
        while heap and heap[0][2]<cutoff:heapq.heappop(heap)
        if heap:
            neg,a,b,raw=heap[0]
            obs=date.fromordinal(-neg)
            if not (obs<=cutoff and a<=cutoff<=b):raise ValueError('시점 오류')
            age=(day-obs).days
            out.append([day,cutoff,obs,a,b,raw,age])
            c['linked']+=1
            c['age_over_10']+=int(age>10)
        else:out.append([day,cutoff,None,None,None,None,None])
    return out,c
