"""Financial statement parsing and ratio calculation."""

import re
from decimal import Decimal as D, InvalidOperation

RULES={
 'assets':(('BS',),'Assets'),
 'liabilities':(('BS',),'Liabilities'),
 'equity':(('BS',),'Equity'),
 'revenue':(('IS','CIS'),'Revenue'),
 'operating_profit':(('IS','CIS'),'dart_OperatingIncomeLoss'),
 'net_profit':(('IS','CIS'),'ProfitLoss'),
 'operating_cash_flow':(('CF',),'CashFlowsFromUsedInOperatingActivities'),
 'basic_eps':(('IS','CIS'),'BasicEarningsLossPerShare')}

def number(s):
    t=str(s).strip().replace(',','')
    if t.startswith('(') and t.endswith(')'): t='-'+t[1:-1]
    try:
        n=D(t)
        return n if n.is_finite() else None
    except InvalidOperation:
        return None

def extract(rows,month):
    values,issues={},[]
    for name,(sections,code) in RULES.items():
        found=set()
        for a in rows:
            if a.get('sj_div') not in sections: continue
            if re.sub('^ifrs(?:-full)?_','',a.get('account_id') or '')!=code: continue
            if (a.get('currency') or 'KRW').upper()!='KRW':
                issues.append(name+'_currency')
                continue
            field='thstrm_amount'
            if month!='12' and a['sj_div'] in ('IS','CIS'):
                field='thstrm_add_amount'
                if month=='03' and number(a.get(field)) is None: field='thstrm_amount'
            n=number(a.get(field))
            if n is not None: found.add(n)
        values[name]=next(iter(found)) if len(found)==1 else None
        if len(found)!=1: issues.append(name+('_conflict' if found else '_missing'))
    a,l,e=(values[k] for k in ('assets','liabilities','equity'))
    if None not in (a,l,e) and abs(a-l-e)>1:
        issues.append('balance_mismatch')
        values['equity']=None
    return values,issues

def pct(a,b):
    if a is not None and b is not None and b>0:
        return round(100*a/b,4)
