"""Answer the brief's analysis areas, draw report charts and export app data."""
import json, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from model import build

OUT=os.path.join(os.path.dirname(__file__),'..')
CH=os.path.join(OUT,'report','charts')
BLUE,ORANGE,AQUA='#257de0','#f47230','#00b894'; GREY='#666666'; INK='#191919'
STATUS={'Critical':'#dc3c3d','Recovering':'#fbb315','Resilient':'#0aac23'}
FOOT='Synthetic data simulated for the 10Alytics Global Hackathon 2026. Not real-world figures.'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
  'axes.edgecolor':'#bbbbbb','axes.labelcolor':GREY,'xtick.color':GREY,'ytick.color':GREY,'axes.grid':True,'grid.color':'#eeeeee','grid.linewidth':0.8,'axes.axisbelow':True})

def save(fig,name,title,sub):
    fig.suptitle(title,x=0.02,ha='left',fontsize=13,fontweight='bold',color=INK,y=0.98)
    fig.text(0.02,0.905,sub,ha='left',fontsize=9.5,color=GREY)
    fig.text(0.02,0.012,FOOT,ha='left',fontsize=8,color=GREY,style='italic')
    fig.subplots_adjust(top=0.82,bottom=0.16,left=0.08,right=0.97)
    fig.savefig(os.path.join(CH,name),dpi=160); plt.close(fig)

c,d,s,p,w,r,meta=build()
F={}
qs=d.sort_values('date_id').year_quarter.tolist(); xt=list(range(0,28,4)); xl=[qs[i][:4] for i in xt]

# 1 ICU
icu=p[p.pandemic_phase.isin(['Pre-Pandemic','Acute Pandemic'])].groupby(['country_name','pandemic_phase']).icu_occupancy_pct.mean().unstack()
icu['chg']=icu['Acute Pandemic']-icu['Pre-Pandemic']; icu=icu.sort_values('chg')
ph=p.groupby('pandemic_phase').icu_occupancy_pct.mean()
F['icu']={'pre':round(ph['Pre-Pandemic'],1),'acute':round(ph['Acute Pandemic'],1),'rise':round(ph['Acute Pandemic']-ph['Pre-Pandemic'],1),
 'smallest':[icu.index[0],round(icu.chg.iloc[0],1)],'largest':[icu.index[-1],round(icu.chg.iloc[-1],1)]}
fig,ax=plt.subplots(figsize=(9,6.4)); y=np.arange(len(icu))
ax.barh(y,icu.chg,color=BLUE,height=0.7); ax.set_yticks(y,icu.index,fontsize=8); ax.set_xlabel('Change in ICU occupancy, percentage points'); ax.grid(axis='y',visible=False)
for yy,v in zip(y,icu.chg): ax.text(v+0.2,yy,f'+{v:.1f}',va='center',fontsize=7,color=GREY)
save(fig,'01_icu_shock.png','ICU occupancy rose in every country during the acute pandemic',f"Change from Pre-Pandemic (2018 Q1-2020 Q1) to Acute Pandemic (2020 Q2-2021 Q3). Average: {F['icu']['pre']}% to {F['icu']['acute']}%.")

# 2 ED
ed=p.groupby('date_id').ed_4hr_pct.mean()
edy=p.groupby('year').ed_4hr_pct.mean()
F['ed']={'pre':round(p[p.pandemic_phase=='Pre-Pandemic'].ed_4hr_pct.mean(),1),'base1819':round(p[p.year.isin([2018,2019])].ed_4hr_pct.mean(),1),'low_q':qs[ed.idxmin()-1],'low':round(ed.min(),1),'q2024q4':round(ed.iloc[-1],1),'y2022':round(edy[2022],1),'y2024':round(edy[2024],1),'low_year':int(edy.idxmin())}
fig,ax=plt.subplots(figsize=(9,4.6)); ax.plot(range(28),ed.values,color=BLUE,lw=2)
ax.axhline(F['ed']['pre'],color=GREY,ls='--',lw=1); ax.text(0,F['ed']['pre']+0.6,f"Pre-pandemic average {F['ed']['pre']}%",fontsize=8,color=GREY)
i=ed.values.argmin(); ax.plot(i,ed.values[i],'o',color=BLUE,ms=8); ax.annotate(f"Lowest: {F['ed']['low']}% ({F['ed']['low_q']})",(i,ed.values[i]),xytext=(i-2,ed.values[i]-5),fontsize=8.5,color=INK)
ax.set_xticks(xt,xl); ax.set_ylabel('% seen within 4 hours'); ax.set_ylim(55,90)
save(fig,'02_ed_4hr.png','Emergency care hit bottom after the acute phase, not during it',f"Average share of ED patients seen within 4 hours, by quarter. 2024 Q4: {F['ed']['q2024q4']}%, still below 2018-19.")

# 3 respiratory
rs=p.groupby('date_id').respiratory_illness_pct.mean(); pre_rs=p[p.pandemic_phase=='Pre-Pandemic'].respiratory_illness_pct.mean()
back=[qs[k-1] for k in rs.index if k>9 and abs(rs[k]-pre_rs)<0.1]
F['resp']={'pre':round(pre_rs,2),'peak':round(rs.max(),2),'peak_q':qs[rs.idxmax()-1],'back_q':back[0] if back else None}

# 4 elective waits
yw=p.groupby(['country_name','year']).elective_wait_weeks.mean().unstack(); ratio=yw[2021]/yw[2019]
ov=p.groupby('year').elective_wait_weeks.mean()
F['waits']={'y2019':round(ov[2019],1),'y2021':round(ov[2021],1),'median_ratio':round(ratio.median(),2),'n_similar':int(((ratio>=1.6)&(ratio<=2.2)).sum()),'n':int(len(ratio)),
 'max':[ratio.idxmax(),round(ratio.max(),2)],'min':[ratio.idxmin(),round(ratio.min(),2)]}
nd=['Sweden','Norway','Denmark','Finland','Germany']
ndq=p[p.country_name.isin(nd)].groupby(['country_name','date_id']).elective_wait_weeks.mean().unstack(0)
nd19=yw.loc[nd,2019]
backq={}
for n_ in nd:
    s_=ndq[n_]; ok=[k for k in s_.index if k>=13 and s_[k]<=nd19[n_]*1.1]; backq[n_]=qs[ok[0]-1] if ok else None
F['nordic_back_within_10pct_of_2019']=backq
uk=p[p.country_name=='United Kingdom'].groupby('year').elective_wait_weeks.mean(); eu=p[p.is_eu_member].groupby('year').elective_wait_weeks.mean()
F['uk_waits']={'uk2019':round(uk[2019],1),'uk2024':round(uk[2024],1),'uk_x2019':round(uk[2024]/uk[2019],2),'eu2019':round(eu[2019],1),'eu2024':round(eu[2024],1),
 'first_year_uk_above_eu':int(uk[uk>eu].index.min())}
fig,ax=plt.subplots(figsize=(9,4.6)); yrs=uk.index
ax.plot(yrs,uk.values,color=ORANGE,lw=2,marker='o',ms=6,label='United Kingdom'); ax.plot(yrs,eu.values,color=BLUE,lw=2,marker='o',ms=6,label='EU members (average)')
ax.text(yrs[-1]+0.08,uk.values[-1],'UK',color=INK,fontsize=9,va='center'); ax.text(yrs[-1]+0.08,eu.values[-1],'EU',color=INK,fontsize=9,va='center')
ax.set_ylabel('Median elective wait, weeks'); ax.legend(frameon=False,loc='upper left'); ax.set_xlim(2017.7,2024.5)
save(fig,'03_uk_vs_eu_waits.png','EU waits recovered after 2021; UK waits stayed near double',f"UK 2024: {F['uk_waits']['uk2024']} weeks, {F['uk_waits']['uk_x2019']}x its 2019 level. EU 2024: {F['uk_waits']['eu2024']} weeks.")
fig,ax=plt.subplots(figsize=(9,4.6))
cols=[BLUE,ORANGE,AQUA,'#6a4ce2','#008a17']
for n_,cc in zip(nd,cols):
    s_=ndq[n_]; s_=s_[s_.index>=13]; ax.plot(s_.index-1,s_.values,color=cc,lw=2,label=n_)
ax.set_xticks(range(12,28,4),[qs[k][:4] for k in range(12,28,4)]); ax.set_ylabel('Median elective wait, weeks'); ax.legend(frameon=False,ncol=5,loc='upper right',fontsize=8)
save(fig,'04_nordics_germany.png','Nordic countries and Germany cleared their backlogs by late 2022','Median elective wait by quarter, 2021 Q1 to 2024 Q4.')

# 5 spending
sp=p.groupby('year').apply(lambda g:pd.Series({'UK':g[g.country_name=='United Kingdom'].health_spend_per_capita_usd.mean(),'EU':g[g.is_eu_member].health_spend_per_capita_usd.mean()}))
ukall=p[p.country_name=='United Kingdom'].health_spend_per_capita_usd.mean(); euall=p[p.is_eu_member].health_spend_per_capita_usd.mean()
F['spend']={'uk_2024':round(sp.UK.iloc[-1]),'eu_2024':round(sp.EU.iloc[-1]),'gap_2024_pct':round((1-sp.UK.iloc[-1]/sp.EU.iloc[-1])*100,1),'uk_avg':round(ukall),'eu_avg':round(euall),'gap_pct':round((ukall/euall-1)*100,1),'gap_each_year_pct':[round(v,1) for v in ((sp.UK/sp.EU-1)*100).tolist()]}
fig,ax=plt.subplots(figsize=(9,4.6)); x=np.arange(len(sp)); wd=0.38
ax.bar(x-wd/2-0.01,sp.UK,wd,color=ORANGE,label='United Kingdom'); ax.bar(x+wd/2+0.01,sp.EU,wd,color=BLUE,label='EU members (average)')
ax.set_xticks(x,sp.index); ax.set_ylabel('USD per person per year'); ax.legend(frameon=False,loc='upper left'); ax.grid(axis='x',visible=False)
save(fig,'05_spend_uk_eu.png',f"The UK spent {abs(F['spend']['gap_pct'])}% less per person than the EU average",f"Health spending per person, 2018-2024. Period averages: UK ${F['spend']['uk_avg']:,}, EU ${F['spend']['eu_avg']:,}.")

# 6 workforce
by=w.groupby('survey_year')[['burnout_index','vacancy_rate_pct']].mean()
corr=w.vacancy_rate_pct.corr(w.burnout_index); slope=np.polyfit(w.vacancy_rate_pct,w.burnout_index,1)[0]
ukv=w[w.country_name=='United Kingdom'].groupby('survey_year').vacancy_rate_pct.mean(); euv=w[w.is_eu_member].groupby('survey_year').vacancy_rate_pct.mean()
hi=w[w.income_group=='High income']; uk_b=hi[hi.country_name=='United Kingdom'].groupby('survey_year').burnout_index.mean(); oth_b=hi[hi.country_name!='United Kingdom'].groupby('survey_year').burnout_index.mean()
F['workforce']={'burnout_peak_year':int(by.burnout_index.idxmax()),'burnout_peak':round(by.burnout_index.max(),1),'burnout_2018':round(by.burnout_index[2018],1),'burnout_2024':round(by.burnout_index[2024],1),
 'vac_burn_r':round(corr,2),'slope':round(slope,2),'uk_vac_2024':round(ukv[2024],1),'eu_vac_2024':round(euv[2024],1),'uk_eu_vac_ratio_2024':round(ukv[2024]/euv[2024],2),
 'uk_burn_drop_2022_24':round(uk_b[2022]-uk_b[2024],1),'other_hi_burn_drop_2022_24':round(oth_b[2022]-oth_b[2024],1)}
fig,ax=plt.subplots(figsize=(9,4.6)); ax.scatter(w.vacancy_rate_pct,w.burnout_index,s=10,color=BLUE,alpha=0.35,edgecolors='none')
xx=np.linspace(w.vacancy_rate_pct.min(),w.vacancy_rate_pct.max(),10); b=np.polyfit(w.vacancy_rate_pct,w.burnout_index,1); ax.plot(xx,np.polyval(b,xx),color=INK,lw=1.5)
ax.set_xlabel('Vacancy rate, % of funded clinical posts'); ax.set_ylabel('Burnout index (0-100)')
save(fig,'06_vacancy_burnout.png','Where more posts sit empty, staff report more burnout',f"Every region and survey year (n={len(w):,}). Correlation r = {F['workforce']['vac_burn_r']}; +{F['workforce']['slope']} burnout points per 1-point rise in vacancies.")
fig,ax=plt.subplots(figsize=(9,4.6)); ax.plot(by.index,by.burnout_index,color=BLUE,lw=2,marker='o',ms=6)
ax.annotate(f"Peak {F['workforce']['burnout_peak']} ({F['workforce']['burnout_peak_year']})",(F['workforce']['burnout_peak_year'],F['workforce']['burnout_peak']),xytext=(2018.3,71),fontsize=9,color=INK,arrowprops=dict(arrowstyle='-',color=GREY))
ax.set_ylabel('Average burnout index'); 
save(fig,'07_burnout_trend.png','Staff burnout peaked in 2022 and is easing',f"Average burnout index across all regions: {F['workforce']['burnout_2018']} in 2018, {F['workforce']['burnout_2024']} in 2024.")

# 7 disease
def tr(col):
    t=p.groupby(['who_region','year'])[col].mean().unstack(); return {k:[round(t.loc[k,2018],2),round(t.loc[k,2024],2)] for k in t.index}
F['cvd']=tr('cardiovascular_prevalence_pct'); F['diabetes']=tr('diabetes_prevalence_pct')
ci=p[p.income_group.isin(['High income','Low income'])].groupby(['income_group','year']).cancer_incidence_per_100k.mean().unstack()
F['cancer']={g:{'2018':round(ci.loc[g,2018],1),'2024':round(ci.loc[g,2024],1),'chg_pct':round((ci.loc[g,2024]/ci.loc[g,2018]-1)*100,1)} for g in ci.index}
fig,axs=plt.subplots(1,2,figsize=(9,4.4))
for ax,g,cc in zip(axs,['High income','Low income'],[BLUE,ORANGE]):
    ax.plot(ci.columns,ci.loc[g],color=cc,lw=2,marker='o',ms=6); ax.set_title(g,fontsize=10,color=INK,loc='left'); ax.set_ylim(0,ci.loc[g].max()*1.15)
axs[0].set_ylabel('Recorded new cancer cases per 100,000')
save(fig,'08_cancer_recorded.png','Recorded cancer rose in high-income countries and fell in low-income ones',f"High income {F['cancer']['High income']['chg_pct']:+}%, low income {F['cancer']['Low income']['chg_pct']:+}% (2018-2024). 'Recorded' depends on diagnosis capacity.")

# 8 triage + capacity
tc=r.triage.value_counts()
F['triage']={k:int(tc.get(k,0)) for k in ['Critical','Recovering','Resilient']}
F['triage_uk']=r[r.country_name=='United Kingdom'].triage.value_counts().to_dict()
F['k4']={'critical':int(r.critical_k4.sum()),'uk_critical':int(r[r.country_name=='United Kingdom'].critical_k4.sum())}
F['triage_means']=r.groupby('triage')[['wait_ratio','ed_gap','vac_2024','burn_2024']].mean().round(2).to_dict('index')
F['capacity']={'beds_total':int(r.beds_total.sum()),'beds_freed':int(r.beds_freed.sum()),'pct':round(r.beds_freed.sum()/r.beds_total.sum()*100,1),'regions_with_gap':int((r.freed_beds_pct>0).sum()),
 'regions_above_best':int((r.alos_2024>r.alos_best+1e-9).sum()),'regions_above_median':int((r.alos_2024>r.alos_median+1e-9).sum()),'gap_best_days_mean':round((r.alos_2024-r.alos_best).mean(),2),'gap_median_days_mean':round((r.alos_2024-r.alos_median).clip(lower=0).mean(),2),'gap_q25_days_mean':round((r.alos_2024-r.alos_bench).clip(lower=0).mean(),2),
 'readm_regions_above_median':int((r.readm_excess_per_1000>0).sum())}
rec=r[['wait_ratio','vac_2024','country_name']]; cl=rec.groupby('country_name')[['wait_ratio','vac_2024']].mean()
F['recovery_vs_vacancy']={'region_r':round(rec.wait_ratio.corr(rec.vac_2024),2),'country_r':round(cl.wait_ratio.corr(cl.vac_2024),2),'country_r_excl_uk':round(cl.drop('United Kingdom').wait_ratio.corr(cl.drop('United Kingdom').vac_2024),2),
 'spend_growth_r':round(r.wait_ratio.corr(r.spend_2024/p[p.pandemic_phase=='Pre-Pandemic'].groupby('system_id').health_spend_per_capita_usd.mean()),2)}
F['efficiency_r2']=round(meta['efficiency_r2'],2)
fig,ax=plt.subplots(figsize=(9,4.6))
for t_ in ['Resilient','Recovering','Critical']:
    q=r[r.triage==t_]; ax.scatter(q.vac_2024,q.wait_ratio,s=28,color=STATUS[t_],edgecolors='white',linewidths=1,label=f"{t_} ({len(q)})")
ax.axhline(1,color=GREY,ls='--',lw=1); ax.text(r.vac_2024.max(),1.01,'back to pre-pandemic waits',fontsize=8,color=GREY,ha='right',va='bottom')
ax.set_xlabel('Vacancy rate 2024, %'); ax.set_ylabel('2024 wait / pre-pandemic wait'); ax.legend(frameon=False,loc='upper left',fontsize=8.5)
save(fig,'09_triage.png',f"Triage: {F['triage']['Critical']} regions are Critical, all 12 UK regions among them",f"Each dot is a region. Groups from k-means on backlog, emergency performance, vacancies and burnout (2024).")
json.dump(F,open(os.path.join(OUT,'report','findings.json'),'w'),indent=1,default=str)

# ---- app data
reg=r.reset_index()[['system_id','system_code','system_name','country_name','iso3','who_region','income_group','area_type','population_thousands','triage','strain_pct','efficiency_pct',
 'wait_pre','wait_peak','wait_2024','wait_ratio','ed_pre','ed_2024','ed_gap','icu_pre','icu_2024','vac_2019','vac_2024','burn_2019','burn_2024','doctors_2024','nurses_2024','spend_2024','beds_2024','beds_total',
 'alos_2024','alos_bench','alos_best','alos_median','critical_k4','freed_beds_pct','beds_freed','readm_2024','readm_bench','readm_excess_per_1000']].round(2)
ts=p.groupby(['country_name','date_id'])[['elective_wait_weeks','ed_4hr_pct','icu_occupancy_pct']].mean().round(2)
series={k:{m:g[m].tolist() for m in ['elective_wait_weeks','ed_4hr_pct','icu_occupancy_pct']} for k,g in ts.groupby(level=0)}
rts=p.groupby(['system_id','date_id'])[['elective_wait_weeks','ed_4hr_pct']].mean().round(1)
rseries={int(k):{m:g[m].tolist() for m in ['elective_wait_weeks','ed_4hr_pct']} for k,g in rts.groupby(level=0)}
glob={m:p.groupby('date_id')[m].mean().round(2).tolist() for m in ['elective_wait_weeks','ed_4hr_pct','icu_occupancy_pct']}
app={'quarters':qs,'phases':d.sort_values('date_id').pandemic_phase.tolist(),'regions':reg.to_dict('records'),'countrySeries':series,'global':glob,'findings':F,
 'countries':c[['country_name','iso3','who_region','income_group','healthcare_model','population_millions']].to_dict('records')}
json.dump(app,open(os.path.join(OUT,'app','data.json'),'w'),separators=(',',':'))
print(json.dumps(F,indent=1,default=str))
