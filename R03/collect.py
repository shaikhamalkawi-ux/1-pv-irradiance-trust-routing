import concurrent.futures as cf,subprocess,pathlib
sites=dict(slv='Alamosa_CO',bon='Bondville_IL',dra='Desert_Rock_NV',fpk='Fort_Peck_MT',gwn='Goodwin_Creek_MS',psu='Penn_State_PA',sxf='Sioux_Falls_SD',tbl='Boulder_CO')
def fetch(pair):
 s,d=pair
 p=pathlib.Path(f'raw/{s}16{d:03}.dat')
 if p.exists() and len(p.read_bytes().splitlines())==1442:return
 url=f'https://gml.noaa.gov/aftp/data/radiation/surfrad/{sites[s]}/2016/{p.name}'
 subprocess.run(['curl','-fsSL','--max-time','22','--retry','1',url,'-o',str(p)])
if __name__=='__main__':
 pathlib.Path('raw').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(6) as pool:list(pool.map(fetch,[(s,d) for d in [15,106,197,289,46,136,228,320,75,167,258,350] for s in sites]))
