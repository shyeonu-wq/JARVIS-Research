"""Conservative point-in-time financial alignment."""

from bisect import bisect_right
from datetime import datetime

def align(days,rows):
    index={r['receipt']:r for r in rows}
    if len(index)!=len(rows): raise ValueError('접수번호 중복')
    for r in rows:
        s,p,d=r['symbol'],r['period'],r['filed_on']
        if not days.get(s): raise ValueError('일봉 없음 '+s)
        if datetime.strptime(d,'%Y%m%d').strftime('%Y%m%d')!=d or d[:6]<=p:
            raise ValueError('접수일 확인 '+r['receipt'])
        if r['prior_receipt']:
            prior=index[r['prior_receipt']]
            if (prior['symbol']!=s or int(prior['period'])!=int(p)-100 or prior['filed_on']>=d):
                raise ValueError('전년 비교 시점 오류 '+r['receipt'])
        i=bisect_right(days[s],d)
        r['first_observed_day']=days[s][i] if i<len(days[s]) else ''
        r['selected_days']=0
    daily=[]
    for s,calendar in sorted(days.items()):
        events=sorted((r for r in rows if r['symbol']==s),key=lambda r:(r['filed_on'],r['receipt']))
        i=0
        best=None
        for day in calendar:
            while i<len(events) and events[i]['filed_on']<day:
                r=events[i]
                if best is None or r['period']>=best['period']:
                    best=r
                i+=1
            if best is not None:
                if best['filed_on']>=day: raise ValueError('시점 오류')
                best['selected_days']+=1
            daily.append(dict(symbol=s,trade_date=day,period=best['period'] if best else '',
                receipt=best['receipt'] if best else '',filed_on=best['filed_on'] if best else ''))
    return daily
