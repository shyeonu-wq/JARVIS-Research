"""Technical indicators and panel quality validation."""

import pandas as pd
import numpy as np

fred='DCOILWTICO DEXKOUS DFEDTARU DGS10 DGS2 NASDAQCOM VIXCLS'.split()

def build(path,out):
    d=pd.read_csv(path,dtype={k:str for k in ['symbol','fin_period','fin_receipt','fin_filed_on']},parse_dates=['trade_date']).sort_values(['symbol','trade_date']).reset_index(drop=True)
    t=d.trade_date
    assert not d.duplicated(['symbol','trade_date']).any()
    assert t.notna().all() and d.groupby('trade_date').symbol.nunique().eq(5).all()
    assert d.groupby('trade_date')[fred].nunique(dropna=False).le(1).all().all()
    assert d[['open','high','low','close','volume']].notna().all().all()
    assert not np.isinf(d.select_dtypes('number')).any().any()
    assert ((d.low>0)&(d.volume>=0)&(d.high>=d[['open','close']].max(axis=1))&(d.low<=d[['open','close']].min(axis=1))).all()
    filed=pd.to_datetime(d.fin_filed_on,format='%Y%m%d')
    assert (filed.isna()|(filed<t)).all()
    assert not pd.to_numeric(d.fin_period).groupby(d.symbol).diff().lt(0).any()
    n=d.volume.gt(0)
    d['active']=n
    d['resume']=n & ~n.groupby(d.symbol).shift(fill_value=True)
    d['segment']=(~n).groupby(d.symbol).cumsum()
    d['raw_change_check']=d.groupby('symbol').close.pct_change(fill_method=None)
    assert not (d.raw_change_check.abs().gt(.5)&~d.resume).any()
    for _,b in d[n].groupby(['symbol','segment']):
        x=b.close
        def ema(z,k):return z.ewm(span=k,adjust=False,min_periods=k).mean()
        for k in [5,20,60]:
            d.loc[b.index,'close_vs_ma'+str(k)]=x/x.rolling(k).mean()-1
        d.loc[b.index,'ret1']=x.pct_change(fill_method=None)
        d.loc[b.index,'vol20']=x.pct_change(fill_method=None).rolling(20).std()
        z=x.diff()
        def wilder(y):
            a=y.copy()
            a.iloc[:14]=np.nan
            if len(a)>14:a.iloc[14]=y.iloc[1:15].mean()
            return a.ewm(alpha=1/14,adjust=False).mean()
        up=wilder(z.clip(lower=0))
        down=wilder(-z.clip(upper=0))
        d.loc[b.index,'rsi14']=100*up/(up+down)
        mac=ema(x,12)-ema(x,26)
        d.loc[b.index,'macd_rel']=mac/x
        d.loc[b.index,'signal_rel']=ema(mac,9)/x
    tech=['ret1','vol20','close_vs_ma5','close_vs_ma20','close_vs_ma60','rsi14','macd_rel','signal_rel']
    core=tech+['fin_debt_to_equity_pct','fin_operating_margin_ytd_pct']
    d['core_ready']=n & d[core].notna().all(axis=1)
    d['fred_complete']=d[fred].notna().all(axis=1)
    for k in fred:d[k+'_missing']=d[k].isna()
    assert d.loc[~n|d.resume,tech].isna().all().all()
    assert not np.isinf(d[tech]).any().any()
    out.mkdir(parents=True,exist_ok=True)
    def save(df,name):df.to_csv(out/name,index=False,encoding='utf-8-sig')
    save(d.drop(columns='raw_change_check'),'panel_features.csv')
    save(d.loc[~n|d.resume,['symbol','trade_date','close','volume','resume','raw_change_check']],'price_review.csv')
    a=d.assign(year=t.dt.year,rows=1,no_filing=filed.isna(),tuesday=t.dt.day_of_week.eq(1),missing_eps=d.fin_basic_eps.isna(),missing_roe=d.fin_annual_roe_pct.isna(),all7_and_core=d.core_ready&d.fred_complete)
    metrics=['rows','active','no_filing','missing_eps','missing_roe','core_ready','all7_and_core']+[k+'_missing' for k in fred]
    save(a.groupby(['symbol','year'])[metrics].sum().reset_index(),'quality_by_year.csv')
    print('rows, active, core, core Tuesdays, core with FRED:',len(a),n.sum(),a.core_ready.sum(),(a.tuesday&a.core_ready).sum(),a.all7_and_core.sum())
    print('FRED Tuesdays', (a.tuesday&a.fred_complete).sum(),'no FX', (a.tuesday&a[fred[:1]+fred[2:]].notna().all(axis=1)).sum())
    print('core by symbol',a.groupby('symbol').core_ready.sum().to_dict())
    print('core with 3 rates',(a.core_ready&a[['DGS2','DGS10','DFEDTARU']].notna().all(axis=1)).sum())
