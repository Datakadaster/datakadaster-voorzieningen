"""Convert Geofabrik OSM PBF to DataKadaster CSV. Requires pip install osmium."""
import argparse,csv,json,os,tempfile
import osmium
p=argparse.ArgumentParser();p.add_argument('pbf');p.add_argument('output');p.add_argument('--date',required=True,help='Dataset date YYYY-MM-DD');a=p.parse_args()
from datetime import date
date.fromisoformat(a.date)
rows={}
def add(tags,lon,lat):
    cat={'doctors':'Huisarts','dentist':'Tandarts','pharmacy':'Apotheek'}.get(tags.get('amenity')) or {'doctor':'Huisarts','dentist':'Tandarts','pharmacy':'Apotheek'}.get(tags.get('healthcare'))
    if tags.get('shop')=='supermarket':cat='Supermarkt'
    if not cat or not (50.7<=lat<=53.7 and 3.2<=lon<=7.3):return
    name=tags.get('name') or tags.get('brand') or cat
    if cat=='Huisarts' and tags.get('healthcare:speciality') not in (None,'general','general_practice','family_medicine'):return
    rows[(cat,name,round(lat,5),round(lon,5))]=(cat,name,lat,lon,'OpenStreetMap-bijdragers / Geofabrik, ODbL 1.0, '+a.date)
class Handler(osmium.SimpleHandler):
    def node(self,n):
        if n.location.valid():add(n.tags,n.location.lon,n.location.lat)
    def way(self,w):
        if not (w.tags.get('amenity') in ('doctors','dentist','pharmacy') or w.tags.get('healthcare') in ('doctor','dentist','pharmacy') or w.tags.get('shop')=='supermarket'):return
        pts=[(n.lon,n.lat) for n in w.nodes if n.location.valid()]
        if pts:
            if len(pts)>1 and pts[0]==pts[-1]:pts.pop()
            add(w.tags,sum(x for x,y in pts)/len(pts),sum(y for x,y in pts)/len(pts))
Handler().apply_file(a.pbf,locations=True,idx='flex_mem')
if not rows or len(rows)>50000:raise SystemExit(f'{len(rows)} locaties; importlimiet 50000. Gebruik een passend regionaal bestand of filter de uitvoer per categorie.')
with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',newline='',dir=os.path.dirname(os.path.abspath(a.output)),delete=False) as f:
    tmp=f.name;w=csv.writer(f);w.writerow(['category','name','lat','lon','source']);w.writerows(sorted(rows.values()))
if os.path.getsize(tmp)>8000000:os.unlink(tmp);raise SystemExit('CSV groter dan 8 MB; importeer per categorie.')
os.replace(tmp,a.output);print(len(rows),'locaties geschreven')
