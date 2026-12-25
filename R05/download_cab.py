import csv,pathlib,subprocess,concurrent.futures
def work(r):
 p=pathlib.Path('bsrn')/(r['station']+'_'+r['month']+'.tab')
 if p.exists(): return f"{r['month']} EXISTING {p.stat().st_size}"
 u='https://doi.pangaea.de/10.1594/PANGAEA.'+r['doi']+'?format=textfile'
 tmp=p.with_suffix('.tmp')
 try:
  subprocess.run(['curl','-fLsS','--max-time','100',u,'-o',str(tmp)],check=True)
  if tmp.stat().st_size<100000: raise ValueError('too small')
  tmp.rename(p)
  return f"{r['month']} OK {p.stat().st_size}"
 except Exception as e: return f"{r['month']} FAIL {e}"
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(8) as ex:
  for msg in ex.map(work,csv.DictReader(open('cab_sources.csv'))): print(msg,flush=True)
