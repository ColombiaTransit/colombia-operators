"""Cross-ref terminal operators (raw/*.csv) met redBus en Pinbus. Output: data/xref.csv"""
import csv,os,re,unicodedata,difflib
STOP=r'\b(s\.?\s?a\.?s?|s a s|sas|ltda|limitada|sociedad|empresa|de|del|la|el|los|las|y|transportes?|transportadora|cooperativa|coop|cia|compania|colombia|oficial)\b'
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\(.*?\)',' ',s); s=re.sub(STOP,' ',s)
    return re.sub(r'[^a-z0-9]','',s)
def load(path,col):
    d={}
    for r in csv.DictReader(open(path,encoding='utf-8-sig')):
        n=norm(r[col])
        if n: d.setdefault(n,r[col])
    return d
REF={'redbus':load('ref/redbus_operators.csv','agency'),'pinbus':load('ref/pinbus_operators.csv','name')}
OV={}
for r in csv.DictReader(open('data/xref_overrides.csv')): OV[(norm(r['name']),r['source'])]=r['agency']
MERGE={};DISPLAY={}
for r in csv.DictReader(open('data/operator_merge.csv',encoding='utf-8')):
    MERGE[norm(r['name'])]=norm(r['canonical']); DISPLAY[norm(r['canonical'])]=r['canonical']
def match(n,src):
    ref=REF[src]
    if (n,src) in OV: return OV[(n,src)],('handmatig' if OV[(n,src)] else '')
    if n in ref: return ref[n],'exact'
    c=[k for k in ref if len(k)>=5 and (k in n or n in k)]
    if c: return ref[c[0]],'substring'
    c=difflib.get_close_matches(n,list(ref),1,0.85)
    if c: return ref[c[0]],'fuzzy'
    return '',''
ops={}
for fn in sorted(os.listdir('raw')):
    if not fn.endswith('.csv'): continue
    for r in csv.DictReader(open('raw/'+fn)):
        nm=r['source_name'].strip(); n=norm(nm); n=MERGE.get(n,n)
        if not n: continue
        o=ops.setdefault(n,{'names':set(),'terms':set(),'phone':'','web':''})
        o['names'].add(nm); o['terms'].add(fn[:-4])
        o['phone']=o['phone'] or r.get('phone',''); o['web']=o['web'] or r.get('website','')
out=[]
for n,o in ops.items():
    rb,rbt=match(n,'redbus'); pb,pbt=match(n,'pinbus')
    out.append({'key':n,'name':DISPLAY.get(n) or sorted(o['names'],key=lambda x:(-len(x),x.isupper(),x.islower(),x))[0],'aliases':'; '.join(sorted(o['names'])),
      'n_terminals':len(o['terms']),'terminals':'; '.join(sorted(o['terms'])),'phone':o['phone'],'website':o['web'],
      'redbus':rb,'redbus_match':rbt,'pinbus':pb,'pinbus_match':pbt,'in_neither':int(not rb and not pb)})
out.sort(key=lambda r:(-r['in_neither'],-r['n_terminals'],r['key']))
w=csv.DictWriter(open('data/xref.csv','w',newline=''),fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
