from pathlib import Path
import pandas as pd,json
x=pd.read_csv('r04_results.csv');cols=['network','site','season','floor','pct']; metrics=['n','k','d','fixed','l10','u10','l25','u25','l50','u50','l100','u100']
groups=x.groupby(cols).agg(days=('k','size'),**{c:(c,'sum') for c in metrics}).reset_index()
q=Path('qatar.html').read_text()
Path('docs').mkdir(exist_ok=True)
Path('docs/index.html').write_text(Path('app_template.html').read_text().replace('QATARBLOCK',q).replace('DATASET',json.dumps(groups.values.tolist(),separators=(',',':'))))
print(len(groups),Path('docs/index.html').stat().st_size)
