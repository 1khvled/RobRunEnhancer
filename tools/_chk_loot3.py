import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']),'kind=',t.get('kind'))
    for f in t['fields']: print('  ',hex(f['off']),f['type'][:55],f['name'])
def show_chain(d,nm,depth=4):
    cur=find(d,nm); n=0
    while cur and n<depth:
        print('  C',cur['name'],'base=',cur.get('base'),'kind=',cur.get('kind'),'fields=',[(hex(f['off']),f['type'],f['name']) for f in cur['fields'][:10]])
        b=cur.get('base')
        if not b: break
        cur=find(d,b.split('.')[-1]); n+=1
print('OLD LootObjectModel chain'); show_chain(old,'LootObjectModel',3)
print('NEW nwi chain'); show_chain(new,'nwi',3)
for nm in ['RandomLootObjectModel','nwv','nwi','LootObjectModel']:
    d=old if nm[0].isupper() else new
    show(d,nm)
print('--- pkl names containing ReferenceData / PrimitiveModel / IPrimitiveData / PrimitiveData in OLD')
for i,t in old.items():
    nm=t['name']
    if any(s in nm for s in ('ReferenceData','PrimitiveModel','IPrimitiveData','PrimitiveData','ReferenceMap')):
        print('OLD',i,nm,'base=',t.get('base'),'kind=',t.get('kind'),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:5]])
print('--- pkl names in NEW matching aliases aae,ard,nfa,nfc,arj,arw,arc,acw,aan')
for i,t in new.items():
    nm=t['name'].split('.')[-1]
    if nm in ('aae','ard','nfa','nfc','arj','arw','arc','acw','aan','aae`1','ard`1','nfa`1','nfc`1','arj`2') or nm.startswith(('aae','ard','nfa','nfc','arj','aan')):
        print('NEW',i,t['name'],'base=',t.get('base'),'kind=',t.get('kind'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:4]])
print('--- OLD closures')
for i,t in old.items():
    nm=t['name'].split('.')[-1]
    if nm.startswith('<>c__DisplayClass') and nm in ('<>c__DisplayClass46_0','<>c__DisplayClass3_0','<>c__DisplayClass5_0`1'):
        print('OCLS',i,t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:5]])
print('--- NEW closures zcd, ipa, iy')
for i,t in new.items():
    nm=t['name'].split('.')[-1]
    if nm in ('zcd','ipa','iy','iy`1') or nm.startswith('iy'):
        print('NCLS',i,t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:5]])