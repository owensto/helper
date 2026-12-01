"""Refresh src/tide-stations.json from NOAA CO-OPS. Run once a month, before the saved range ends:
    python3 scripts/fetch_tide_stations.py 20270201 20270531
Stations: the nearest NOAA tide prediction station within 40 km of each US saltwater trip,
plus every primary NOAA station (live water level gauge with tide predictions)."""
import datetime
import json,math,collections,urllib.request,urllib.parse,concurrent.futures,time,sys
BEGIN,END=sys.argv[1],sys.argv[2]
S=json.load(urllib.request.urlopen('https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json?type=tidepredictions',timeout=90))['stations']
import pathlib
R=str(pathlib.Path(__file__).resolve().parents[1])+'/'
loc=json.load(open(R+'src/atlas-locations.json'))['locations']
trips=json.load(open(R+'src/world.json'))['trips']
def d(a,b,c,e):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((e-b)*p/2)**2;return 12742*math.asin(math.sqrt(x))
US=[s for s in S if s['state'] and len(s['state'])==2 and s['state'] not in ('AS','FM','GU','MH','PW','MP')]
pick={}
for t in trips:
    if t.get('water') not in ('Saltwater','Brackish') or t.get('country')!='United States':continue
    l=loc.get(t['id'])
    if not l or not isinstance(l.get('lat'),(int,float)):continue
    s=min(US,key=lambda s:d(l['lat'],l['lon'],s['lat'],s['lng']));km=d(l['lat'],l['lon'],s['lat'],s['lng'])
    if km<=40:pick.setdefault(s['id'],{'id':s['id'],'name':s['name'],'state':s['state'],'type':s['type'],'reference_id':s.get('reference_id') or None,'lat':s['lat'],'lon':s['lng'],'tz':s.get('timezonecorr'),'trips':[]})['trips'].append({'id':t['id'],'km':round(km,1)})
# NOAA's primary stations: every US station with a live water level gauge and tide predictions.
# These are the main ports and the best known places, with or without a Castward trip next to them.
STATES_OK={'AK','AL','CA','CT','DE','FL','GA','HI','LA','MA','MD','ME','MS','NC','NH','NJ','NY','OR','PA','RI','SC','TX','VA','WA'}
LIVE={s['id'] for s in json.load(urllib.request.urlopen('https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json?type=waterlevels',timeout=90))['stations']}
for s in US:
    if s['id'] in LIVE and s['state'] in STATES_OK:
        pick.setdefault(s['id'],{'id':s['id'],'name':s['name'],'state':s['state'],'type':s['type'],'reference_id':s.get('reference_id') or None,'lat':s['lat'],'lon':s['lng'],'tz':s.get('timezonecorr'),'trips':[]})
def get(u):
    for i in range(3):
        try:return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'tide-table-builder'}),timeout=40))
        except Exception as e:err=e;time.sleep(2)
    return {'error':str(err)}
def work(st):
    q=urllib.parse.urlencode({'product':'predictions','application':'tide_tables','begin_date':BEGIN,'end_date':END,'datum':'MLLW','station':st['id'],'time_zone':'lst_ldt','units':'english','interval':'hilo','format':'json'})
    p=get('https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?'+q)
    st['predictions']=[[x['t'],x['v'],x['type']] for x in p.get('predictions',[])]
    if 'predictions' not in p: st['error']=json.dumps(p)[:200]
    dt=get('https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/%s/datums.json?units=english'%st['id'])
    st['datums']={x['name']:x['value'] for x in (dt.get('datums') or []) if x.get('value') is not None}
    st['epoch']=dt.get('epoch')
    return st
# Keep stations already saved for the same date range: NOAA blocks an address that asks too fast (HTTP 403).
iso=lambda x:x[:4]+'-'+x[4:6]+'-'+x[6:]
try:
    old=json.load(open(R+'src/tide-stations.json'))
    have={s['id']:s for s in old['stations']} if old.get('range')==[iso(BEGIN),iso(END)] else {}
except Exception:
    have={}
out=[]
for st in sorted(pick.values(),key=lambda s:s['id'] not in have):  # saved stations first
    if st['id'] in have:
        st.update({k:have[st['id']][k] for k in ('predictions','datums','epoch')});out.append(st);continue
    time.sleep(1.5);out.append(work(st))  # one request at a time
    if '403' in st.get('error','') or 'Forbidden' in st.get('error',''):
        print('NOAA refused the request; stop here and run again later');break

print('not saved:',[s['name'] for s in out if len(s.get('predictions',[]))<=100][:80])
out=[s for s in out if len(s['predictions'])>100]
assert len(out)>=60, 'NOAA returned too few stations; keep the old file'
for s in out:
    s.pop('error',None);s['datums']={k:s['datums'][k] for k in ('MN','GT') if k in s.get('datums',{})}
    s['predictions']=[[t,round(float(v),2),k] for t,v,k in s['predictions']]
json.dump({'source':'https://tidesandcurrents.noaa.gov/','sourceName':'NOAA Center for Operational Oceanographic Products and Services (CO-OPS)','fetched':datetime.date.today().isoformat(),'datum':'MLLW','units':'feet','timeZone':'local standard or daylight time at the station','range':[iso(BEGIN),iso(END)],'stations':out},open(R+'src/tide-stations.json','w'),separators=(',',':'))
print(len(out),'stations saved')
