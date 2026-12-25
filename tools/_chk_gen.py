import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def dump(d,nm):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'name=',t['name'],'base=',t['base'],'kind=',t.get('kind'),'nf=',len(t['fields']),'rawkeys=',[k for k in t if k not in ('fields',)])
    for k,f in enumerate(t['fields'][:12]): print('   ',k,hex(f['off']),f['type'],f['name'])
for nm in ['PrimitiveModel`1','IPrimitiveData`1','IPrimitiveModel`1','ReferenceData`1','ReferenceMapData`2','BoolData','IntData','Enum`1','ReadOnlyEnum`1','EnumItem','MyEnumItem']:
    dump(old,nm)
for nm in ['aan`1','nfa`1','nfc`1','ard`1','arp','art`1','aae`1','arj`2','arw','arc','acw`1','ack`1','xpz','xpe']:
    dump(new,nm)