"""Schone lijst van vervoerders die niet op redBus of Pinbus staan. Input: data/xref.csv, data/terminals.csv. Output: data/operators.csv"""
import csv,re
T={r['stop_id']:re.sub(r'^Terminal (de |del )?(Transportes de )?','',r['name']) for r in csv.DictReader(open('data/terminals.csv',encoding='utf-8'))}
T['MEDELLIN']='Medellín (Sur/Norte onbekend)'
SMALL={'de','del','la','las','los','el','y'}
KEEP=re.compile(r'^(S\.?A\.?S?\.?|LTDA|O\.C\.)$',re.I)
def clean(n):
    n=re.sub(r'\s+(S\.?A\.?S?\.?|SAS|LTDA\.?)\s*$','',n.strip(),flags=re.I).strip()
    if n.isupper() or n.islower():
        w=n.lower().split()
        n=' '.join(x if (i and x in SMALL) else x[:1].upper()+x[1:] for i,x in enumerate(w))
    return n
def web(u):
    u=u.strip()
    return ('https://'+u) if u and not u.startswith('http') else u
FEEDS={r['key']:r for r in csv.DictReader(open('data/feeds.csv',encoding='utf-8'))}
WEB={r['key']:r['website'] for r in csv.DictReader(open('data/websites.csv',encoding='utf-8'))}  # manual websites (override/addition)
FEED_URL='https://colombiatransit.github.io/colombia-intercity-gtfs/feeds/{}.zip'
rows=[]
for r in csv.DictReader(open('data/xref.csv',encoding='utf-8')):
    if r['in_neither']!='1': continue
    terms=[t.strip() for t in r['terminals'].split(';')]
    rows.append({'name':clean(r['name']),'aliases':r['aliases'],
      'terminals':'; '.join(sorted({T.get(t,t) for t in terms})),'n_terminals':r['n_terminals'],
      'phone':r['phone'].strip(' |'),'website':web(WEB.get(r['key']) or r['website']),
      'gtfs_slug':FEEDS.get(r['key'],{}).get('slug',''),'gtfs_status':FEEDS.get(r['key'],{}).get('status',''),
      'gtfs_feed':(FEEDS[r['key']].get('feed_url') or FEED_URL.format(FEEDS[r['key']]['slug'])) if FEEDS.get(r['key'],{}).get('status')=='timetable' else '',
      'gtfs_source':FEEDS.get(r['key'],{}).get('source','')})
rows.sort(key=lambda x:x['name'].lower())
w=csv.DictWriter(open('data/operators.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(sum(1 for x in rows if x['gtfs_status']=='timetable'),'with GTFS feed;',len(rows),'operators;',sum(1 for x in rows if x['website']),'met website;',sum(1 for x in rows if x['phone']),'met telefoon')
