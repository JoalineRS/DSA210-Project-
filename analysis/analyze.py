"""Reproduce the study from archived trend snapshots and the extracted CPI data.
Run from any directory: python analysis/analyze.py
"""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import csv, gzip, hashlib, json, random
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from topics import classify, strict_price, ECONOMIC, RULES
from robustness import checks

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw'
RESULTS=ROOT/'results'
DOCS=ROOT/'docs'
START='2022-07-01'; END='2023-06-30'
TZ=timezone(timedelta(hours=3))
REGIONS={'Turkey':'Türkiye','Istanbul':'Istanbul'}
CATEGORIES=list(RULES)
MIN_SNAPSHOTS=60 # working threshold for adequate daily coverage
WINDOWS=[('Pre-round 1','2023-05-01','2023-05-13'),('Two-round election period','2023-05-14','2023-05-28'),('Post-round 2','2023-05-29','2023-06-10')]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def parse():
    files=sorted(RAW.glob('*.jsons.gz'))
    assert len(files)==24, f'Expected 24 monthly trend archives; found {len(files)}'
    days=defaultdict(Counter)
    topic_counts=defaultdict(Counter)
    distinct=defaultdict(set); distinct_econ=defaultdict(set); window_counts=defaultdict(Counter)
    dates_to_window={day.strftime('%Y-%m-%d'):label for label,a,b in WINDOWS for day in pd.date_range(a,b)}
    alltopics=Counter(); primarytopics=Counter()
    manifest=[]
    seen=set(); audit=Counter()
    for path in files:
        region=REGIONS[path.name.split('_')[0]]
        filecount=0; nslots=0
        with gzip.open(path,'rt',encoding='utf-8') as f:
            for line in f:
                record=json.loads(line)
                filecount+=1
                ts=datetime.fromisoformat(record['as_of'].replace('Z','+00:00'))
                date=ts.astimezone(TZ).date().isoformat()
                if not START<=date<=END: audit['out_of_range']+=1;continue
                key=(region,ts)
                if key in seen:audit['duplicate_snapshot']+=1;continue
                seen.add(key)
                trends=record['trends']
                if not trends:audit['empty_snapshot']+=1;continue
                row=days[(region,date)]
                row['snapshots']+=1
                for rank, item in enumerate(trends,1):
                    name=item['name']
                    if not isinstance(name,str) or not name.strip():
                        audit['invalid_name']+=1;continue
                    row['slots']+=1;nslots+=1
                    row['missing_volume']+=item.get('tweet_volume') is None
                    if rank<=10:row['top10_slots']+=1
                    labels=classify(name)
                    broad=any(k in ECONOMIC for k in labels)
                    strict=strict_price(name)
                    alltopics[name]+=1
                    distinct[(region,date)].add(name)
                    if broad:
                        primarytopics[name]+=1
                        distinct_econ[(region,date)].add(name)
                        if date in dates_to_window:
                            window_counts[(region,dates_to_window[date])][name]+=1
                    for cat in CATEGORIES:
                        if cat in labels:
                            row[cat]+=1
                            topic_counts[(region,cat)][name]+=1
                    if broad:
                        row['economic']+=1
                        topic_counts[(region,'Economic')][name]+=1
                        if rank<=10:row['economic_top10']+=1
                    if strict:
                        row['strict']+=1
                        if rank<=10:row['strict_top10']+=1
        manifest.append(dict(file=path.name,sha256=digest(path),raw_snapshots=filecount,retained_slots=nslots))
    # Materialize complete calendar, so missing coverage is represented explicitly.
    all_days=pd.date_range(START,END).strftime('%Y-%m-%d')
    records=[]
    for region in REGIONS.values():
        for date in all_days:
            c=days[(region,date)]
            r={'region':region,'date':date,'month':date[:7]}
            for col in ['snapshots','slots','missing_volume','top10_slots','economic','strict','economic_top10','strict_top10']+CATEGORIES:
                r[col]=c[col]
            for col in ['economic','strict']+CATEGORIES:
                r[col+'_pct']=100*c[col]/c['slots'] if c['slots'] else np.nan
            for col in ['economic','strict']:
                r[col+'_top10_pct']=100*c[col+'_top10']/c['top10_slots'] if c['top10_slots'] else np.nan
            r['distinct_names']=len(distinct[(region,date)])
            r['economic_distinct']=len(distinct_econ[(region,date)])
            r['economic_distinct_pct']=100*r['economic_distinct']/r['distinct_names'] if r['distinct_names'] else np.nan
            # Currency is a subset of the broad union. Dropping all currency-coded slots
            # is conservative: names with multiple economic labels are also excluded.
            r['economic_no_currency_pct']=100*(c['economic']-c['Currency'])/c['slots'] if c['slots'] else np.nan
            r['coverage_ok']=c['snapshots']>=MIN_SNAPSHOTS
            records.append(r)
    daily=pd.DataFrame(records)
    mf=pd.DataFrame(manifest)
    mf.to_csv(RESULTS/'source_manifest.csv',index=False)
    topics=[]
    for (region,category), counts in topic_counts.items():
        for name, n in counts.most_common(12):
            topics.append(dict(region=region,category=category,topic=name,appearances=n))
    pd.DataFrame(topics).to_csv(RESULTS/'top_topics.csv',index=False)
    # Reproducible annotation sample: popularity-weighted independent draw without replacement
    # within match/unmatched groups, to audit topic names as opposed to individual tweets.
    rng=random.Random(210)
    def sample(counter,n):
        pool=dict(sorted(counter.items()))
        taken=[]
        for _ in range(min(n,len(pool))):
            k=rng.choices(list(pool),weights=list(pool.values()),k=1)[0]
            taken.append((k,pool.pop(k)))
        return taken
    pos=sample(primarytopics,40)
    neg=sample(Counter({k:v for k,v in alltopics.items() if k not in primarytopics}),40)
    audit_sample=[dict(topic=k,appearances=v,rule_economic=int(k in primarytopics),rule_categories='; '.join(classify(k))) for k,v in pos+neg]
    with open(RESULTS/'audit_sample.csv','w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(audit_sample[0]));w.writeheader();w.writerows(audit_sample)
    window_topics=[dict(region=region,window=window,topic=name,appearances=count,categories='; '.join(classify(name)))
                   for (region,window),counter in window_counts.items() for name,count in counter.most_common(8)]
    window_topics=pd.DataFrame(window_topics)
    window_topics.to_csv(RESULTS/'window_topics.csv',index=False)
    return daily, mf, audit, pd.DataFrame(topics), window_topics

def price_data():
    c=pd.read_csv(ROOT/'data/cpi.csv')
    c=c.sort_values(['country','metric','month'])
    assert not c.duplicated(['country','metric','month']).any()
    assert len(c)==96 and c.cpi.gt(0).all()
    c['mom_pct']=c.groupby(['country','metric']).cpi.pct_change()*100
    c['yoy_pct']=c.groupby(['country','metric']).cpi.pct_change(12)*100
    base=c[c.month=='2022-06'].set_index(['country','metric']).cpi
    c['price_index_june22']=c.apply(lambda r:100*r.cpi/base[r.country,r.metric],axis=1)
    # A fixed amount of local money buys this much of its June 2022 basket (relative, not currency conversion)
    c['fixed_budget_buying_power']=10000/c.price_index_june22
    return c[c.month.between('2022-07','2023-06')].copy()

def summarize(daily,cpi):
    retained=daily[daily.coverage_ok].copy()
    columns=['economic_pct','strict_pct','economic_top10_pct','strict_top10_pct','economic_distinct_pct','economic_no_currency_pct']+[c+'_pct' for c in CATEGORIES]
    monthly=retained.groupby(['region','month'])[columns].mean().reset_index()
    counts=daily.groupby(['region','month']).agg(all_days=('date','size'),observed_days=('snapshots',lambda s:(s>0).sum()),valid_days=('coverage_ok','sum'),snapshots=('snapshots','sum'),slots=('slots','sum'),missing_volume=('missing_volume','sum')).reset_index()
    monthly=counts.merge(monthly,on=['region','month'],how='left')
    monthly['volume_missing_pct']=100*monthly.missing_volume/monthly.slots
    loose=daily[daily.snapshots>0].groupby(['region','month']).economic_pct.mean().rename('economic_all_observed_pct').reset_index()
    monthly=monthly.merge(loose,on=['region','month'],how='left')
    assert len(monthly)==24
    monthly.to_csv(RESULTS/'monthly_attention.csv',index=False,float_format='%.6f')
    cpi.to_csv(RESULTS/'prices.csv',index=False,float_format='%.6f')
    daily.to_csv(RESULTS/'daily_attention.csv',index=False,float_format='%.6f')
    # Exploratory associations at the correct monthly unit; 12 observations, no causal interpretation.
    corr=[]
    for region in REGIONS.values():
        A=monthly[monthly.region==region]
        for measure,econ in [('economic_pct','mom_pct'),('strict_pct','mom_pct'),('economic_pct','yoy_pct'),('strict_pct','yoy_pct'),('economic_top10_pct','mom_pct'),('economic_distinct_pct','mom_pct'),('economic_no_currency_pct','mom_pct')]:
            z=A.merge(cpi[(cpi.country=='TUR')&(cpi.metric=='Headline')],on='month').dropna(subset=[measure,econ])
            rho=float(spearmanr(z[measure],z[econ]).statistic)
            loo=[float(spearmanr(z.drop(index=i)[measure],z.drop(index=i)[econ]).statistic) for i in z.index]
            corr.append(dict(region=region,attention=measure,inflation=econ,n=len(z),rho=rho,loo_min=min(loo),loo_max=max(loo)))
    pd.DataFrame(corr).to_csv(RESULTS/'correlations.csv',index=False,float_format='%.6f')
    # Matched-day comparison. This is not a treatment/control design.
    piv=retained.pivot(index='date',columns='region',values='economic_pct').dropna()
    diff=piv['Istanbul']-piv['Türkiye']
    # Consecutive-day blocks (circular moving blocks), descriptive uncertainty, not population inference.
    rng=np.random.default_rng(210)
    vals=diff.to_numpy(); block=7
    boot=[]
    for _ in range(2000):
        inds=(rng.integers(0,len(vals),size=(len(vals)+block-1)//block)[:,None]+np.arange(block))%len(vals)
        boot.append(vals[inds.ravel()[:len(vals)]].mean())
    windows=[]
    for region in REGIONS.values():
        z=retained[retained.region==region]
        for label,a,b in WINDOWS:
            zz=z[z.date.between(a,b)]
            windows.append(dict(region=region,window=label,start=a,end=b,valid_days=len(zz),economic_pct=zz.economic_pct.mean(),strict_pct=zz.strict_pct.mean(),election_pct=zz.Election_pct.mean(), distinct_pct=zz.economic_distinct_pct.mean(),no_currency_pct=zz.economic_no_currency_pct.mean(),
                                prices_pct=zz.Prices_pct.mean(), income_pct=zz['Income/employment_pct'].mean(),
                                currency_pct=zz.Currency_pct.mean(), housing_pct=zz.Housing_pct.mean()))
    pd.DataFrame(windows).to_csv(RESULTS/'election_windows.csv',index=False,float_format='%.6f')
    return monthly,corr,windows,dict(matched_days=len(diff),mean_diff_pp=float(diff.mean()),bootstrap_95=[float(x) for x in np.percentile(boot,[2.5,97.5])])

def build():
    RESULTS.mkdir(exist_ok=True);DOCS.mkdir(exist_ok=True)
    daily,manifest,audit,topics,window_topics=parse(); cpi=price_data()
    monthly,corr,windows,paired=summarize(daily,cpi)
    alignment=checks(daily,monthly,cpi)
    alignment.to_csv(RESULTS/'alignment_checks.csv',index=False,float_format='%.6f')
    summary={'snapshots':int(daily.snapshots.sum()),'slots':int(daily.slots.sum()),'missing_volume_pct':float(100*daily.missing_volume.sum()/daily.slots.sum()),'valid_days':int(daily.coverage_ok.sum()),'days_total':len(daily),'coverage_threshold':MIN_SNAPSHOTS,'audit':dict(audit),'paired':paired,'files':len(manifest)}
    def records(df):return json.loads(df.to_json(orient='records'))
    data=dict(summary=summary,monthly=records(monthly),daily=records(daily[['region','date','snapshots','coverage_ok','economic_pct','strict_pct','economic_top10_pct','economic_no_currency_pct','Election_pct']]),prices=records(cpi),correlations=corr,election_windows=windows,top_topics=records(topics),alignment_checks=records(alignment),window_topics=records(window_topics))
    (RESULTS/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    (DOCS/'data.js').write_text('window.PROJECT_DATA='+json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))+';\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    print(monthly[['region','month','valid_days','economic_pct','strict_pct','economic_top10_pct']].to_string(index=False))
    print(pd.DataFrame(corr).to_string(index=False))
    print(pd.DataFrame(windows).to_string(index=False))
    print(cpi[cpi.month=='2023-06'][['country','metric','price_index_june22','fixed_budget_buying_power','yoy_pct']].to_string(index=False))
    return data
if __name__=='__main__':build()
