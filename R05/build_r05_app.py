import json,pathlib,pandas as pd
p=pathlib.Path(__file__).resolve().parent
s=pd.read_csv(p/'r05_summary.csv')
s['season']=s.season.fillna('All')
keep=['site','phase','season','floor','pct','days','blocks','n','k','removed','replacement_pct','low','high','random_expected_pct','raw_runs','relative_lost_runs','raw_run_lost_pct','run_low','run_high','random_expected_run_lost_pct']
data=s[keep].round(5).to_dict('records')
d=pd.read_csv(p/'r05_daily.csv'); ex=d[(d.phase=='temporal_test')&(d.floor==50)&(d.pct==10)].iloc[0]
example={a:int(ex[a]) for a in ['n','k','intersection']};example.update(day=ex.day,doi=ex.doi)
html=(p/'app_r05_template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))).replace('__EXAMPLE__',json.dumps(example))
(p/'docs').mkdir(exist_ok=True);(p/'docs/r05.html').write_text(html)
