"""Region-level triage, efficiency and avoidable bed-days. Outputs ../app/data.json-ready frames."""
import pandas as pd, numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from load import load

def build():
    c,d,s,p,w=load()
    cols=['elective_wait_weeks','ed_4hr_pct','icu_occupancy_pct','avg_length_of_stay_days','readmission_30d_pct','health_spend_per_capita_usd','beds_per_1000','excess_mortality_per_100k']
    pre=p[p.year.isin([2018,2019])].groupby('system_id')[cols].mean()   # 2018-2019 baseline (matches verification workbook)
    y24=p[p.year==2024].groupby('system_id')[cols].mean()
    peak=p[p.year.isin([2020,2021,2022])].groupby('system_id').elective_wait_weeks.max()
    wf=w.pivot_table(index='system_id',columns='survey_year',values=['vacancy_rate_pct','burnout_index','nurses_per_1000','doctors_per_1000'])
    r=s.set_index('system_id')[['system_code','system_name','country_id','area_type','population_thousands']].join(c.set_index('country_id')[['country_name','iso3','who_region','income_group','is_eu_member']],on='country_id')
    r['wait_pre']=pre.elective_wait_weeks; r['wait_peak']=peak; r['wait_2024']=y24.elective_wait_weeks
    r['wait_ratio']=r.wait_2024/r.wait_pre
    r['ed_pre']=pre.ed_4hr_pct; r['ed_2024']=y24.ed_4hr_pct; r['ed_gap']=r.ed_2024-r.ed_pre
    r['icu_pre']=pre.icu_occupancy_pct; r['icu_2024']=y24.icu_occupancy_pct
    r['vac_2024']=wf['vacancy_rate_pct'][2024]; r['burn_2024']=wf['burnout_index'][2024]
    r['vac_2019']=wf['vacancy_rate_pct'][2019]; r['burn_2019']=wf['burnout_index'][2019]
    r['doctors_2024']=wf['doctors_per_1000'][2024]; r['nurses_2024']=wf['nurses_per_1000'][2024]
    r['spend_2024']=y24.health_spend_per_capita_usd; r['beds_2024']=y24.beds_per_1000
    r['alos_2024']=y24.avg_length_of_stay_days; r['readm_2024']=y24.readmission_30d_pct
    # --- triage: cluster on residual damage + current workforce strain
    feats=pd.DataFrame({'backlog':r.wait_ratio,'ed_loss':-r.ed_gap,'vacancy':r.vac_2024,'burnout':r.burn_2024})
    Z=StandardScaler().fit_transform(feats); r['strain_score']=Z.mean(axis=1)
    km=KMeans(3,n_init=50,random_state=42).fit(Z)
    km4=KMeans(4,n_init=50,random_state=42).fit(Z); o4=pd.Series(km4.cluster_centers_.mean(axis=1)).sort_values().index
    r['critical_k4']=[k==o4[-1] for k in km4.labels_]
    order=pd.Series(km.cluster_centers_.mean(axis=1)).sort_values().index
    names=dict(zip(order,['Resilient','Recovering','Critical'])); r['triage']=[names[k] for k in km.labels_]
    # strain percentile 0-100 for display
    r['strain_pct']=(r.strain_score.rank(pct=True)*100).round(0)
    # --- efficiency: performance vs inputs (residual of regression)
    perf=pd.DataFrame({'ed':r.ed_2024,'wait':-r.wait_2024,'readm':-r.readm_2024})
    r['performance']=StandardScaler().fit_transform(perf).mean(axis=1)
    X=pd.DataFrame({'log_spend':np.log(r.spend_2024),'docs':r.doctors_2024,'nurses':r.nurses_2024,'beds':r.beds_2024})
    lr=LinearRegression().fit(X,r.performance); r['efficiency']=r.performance-lr.predict(X)
    r['efficiency_pct']=(r.efficiency.rank(pct=True)*100).round(0)
    eff_r2=lr.score(X,r.performance)
    # --- avoidable bed-days proxy: length of stay vs the best quarter of regions in the SAME country
    #     (same health system, so the gap is operational rather than structural)
    bench=r.groupby('country_name').alos_2024.transform(lambda x:x.quantile(.25))
    r['alos_best']=r.groupby('country_name').alos_2024.transform('min'); r['alos_median']=r.groupby('country_name').alos_2024.transform('median')
    r['alos_bench']=bench
    r['freed_beds_pct']=((r.alos_2024-bench).clip(lower=0)/r.alos_2024*100)
    r['beds_total']=r.beds_2024*r.population_thousands          # beds = per-1000 rate x thousands of people
    r['beds_freed']=r.beds_total*r.freed_beds_pct/100
    r['extra_patients_pct']=((r.alos_2024/bench).clip(lower=1)-1)*100
    rb=r.groupby('country_name').readm_2024.transform('median'); r['readm_bench']=rb
    r['readm_excess_per_1000']=((r.readm_2024-rb).clip(lower=0)*10)   # pct points -> per 1,000 discharges
    return c,d,s,p,w,r,{'efficiency_r2':eff_r2,'kmeans_inertia':km.inertia_}

if __name__=='__main__':
    pd.set_option('display.width',220); pd.set_option('display.max_rows',60)
    *_,r,meta=build()
    print(meta)
    print(r.triage.value_counts())
    print(r.groupby('triage')[['wait_ratio','ed_gap','vac_2024','burn_2024','strain_score']].mean().round(2))
    t=r.groupby(['country_name','triage']).size().unstack(fill_value=0); print(t.sort_values('Critical',ascending=False).head(15)); print(t.sort_values('Resilient',ascending=False).head(10))
    print(r[['freed_beds_pct','extra_patients_pct','readm_excess_per_1000','efficiency']].describe().round(2))
    print(r.groupby('country_name').efficiency.mean().sort_values().round(2).to_string())
