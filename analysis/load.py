import pandas as pd, os
D=os.path.join(os.path.dirname(__file__),'..','data')
def r(n): return pd.read_csv(os.path.join(D,n),encoding='utf-8-sig')
def load():
    c=r('country.csv'); d=r('date.csv'); s=r('health_system.csv'); p=r('fact_health_performance.csv'); w=r('workforce.csv')
    p=p.merge(d[['date_id','year','quarter','year_quarter','pandemic_phase']],on='date_id').merge(c[['country_id','iso3','country_name','who_region','income_group','is_eu_member','is_oecd_member','healthcare_model']],on='country_id').merge(s[['system_id','system_code','system_name','area_type','population_thousands']],on='system_id')
    w=w.merge(c[['country_id','iso3','country_name','who_region','income_group','is_eu_member']],on='country_id').merge(s[['system_id','system_code','population_thousands']],on='system_id')
    return c,d,s,p,w
