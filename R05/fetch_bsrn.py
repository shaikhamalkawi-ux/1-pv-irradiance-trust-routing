import pathlib,csv,subprocess,concurrent.futures
def download(r):
 p=pathlib.Path('bsrn')/(r['station']+'_'+r['month']+'.tab')
 if p.exists() and p.stat().st_size>10000:return str(p)
 url='https://doi.pangaea.de/10.1594/PANGAEA.'+r['doi']+'?format=textfile'
 subprocess.run(['curl','-fLsS','--retry','2','--max-time','90',url,'-o',str(p)],check=True)
 return str(p)
if __name__=='__main__':
 pathlib.Path('bsrn').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(4) as pool:
  for p in pool.map(download,list(csv.DictReader(open('bsrn_sources.csv')))):print(p)
