import csv,os,re,unicodedata,difflib,sys
STOP=r'\b(s\.?\s?a\.?s?|s a s|sas|ltda|limitada|sociedad|empresa|de|del|la|el|los|las|y|transportes?|transportadora|cooperativa|coop|cia|compania|colombia|oficial)\b'
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\(.*?\)',' ',s); s=re.sub(STOP,' ',s)
    return re.sub(r'[^a-z0-9]','',s)
rb={}
for r in csv.DictReader(open('ref/redbus_operators.csv',encoding='utf-8-sig')):
    n=norm(r['agency'])
    if n: rb.setdefault(n,r)
T={r['stop_id']:r['name'] for r in csv.DictReader(open('data/terminals.csv'))}
ops={}
for fn in sorted(os.listdir('raw')):
    if not fn.endswith('.csv'): continue
    sid=fn[:-4]
    for r in csv.DictReader(open('raw/'+fn)):
        nm=r['source_name'].strip(); n=norm(nm)
        if not n: continue
        o=ops.setdefault(n,{'names':set(),'terms':set(),'phone':'','web':''})
        o['names'].add(nm); o['terms'].add(sid)
        o['phone']=o['phone'] or r.get('phone',''); o['web']=o['web'] or r.get('website','')
keys=list(rb)
OV={r['name']:r['redbus_agency'] for r in csv.DictReader(open('data/xref_overrides.csv'))}
OVN={norm(k):v for k,v in OV.items()}
out=[]
for n,o in ops.items():
    m=''; how=''
    if n in OVN: m,how=OVN[n],('handmatig' if OVN[n] else '')
    elif n in rb: m,how=rb[n]['agency'],'exact'
    else:
        c=[k for k in keys if len(k)>=5 and (k in n or n in k)]
        if c: m,how=rb[c[0]]['agency'],'substring'
        else:
            c=difflib.get_close_matches(n,keys,1,0.85)
            if c: m,how=rb[c[0]]['agency'],'fuzzy'
    out.append({'key':n,'name':sorted(o['names'],key=lambda x:(-len(x)))[0],'aliases':'; '.join(sorted(o['names'])),
      'n_terminals':len(o['terms']),'terminals':'; '.join(sorted(o['terms'])),'phone':o['phone'],'website':o['web'],
      'redbus_match':m,'match_type':how})
out.sort(key=lambda r:(bool(r['redbus_match']),-r['n_terminals'],r['key']))
w=csv.DictWriter(open('data/xref_redbus.csv','w',newline=''),fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
inrb=[r for r in out if r['redbus_match']]
print('totaal',len(out),'in redBus',len(inrb),'niet',len(out)-len(inrb))
from collections import Counter; print(Counter(r['match_type'] for r in inrb))
print('--- niet in redBus, >=2 terminals ---')
for r in out:
    if not r['redbus_match'] and r['n_terminals']>=2: print(r['n_terminals'],r['name'])
