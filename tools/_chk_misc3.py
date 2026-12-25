import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['nwi','zcv','zcm','zct','zcd','nkf','nee','ney','vta','irt','xpe','arx','aan<bool>','aan<int>','art<e>','acd','acm<e>']:
    t=find(new,nm)
    if not t: print('NEW',nm,'MISS'); continue
    print('NEW',nm,'base=',t.get('base'),'kind=',t.get('kind'),'nf=',len(t['fields']),[(hex(f['off']),f['type'][:48],f['name']) for f in t['fields'][:10]])
for nm in ['car','heli','ssf','nrv']:
    pass
# car/heli desc types
for nm in ['ssf','nrv']:
    t=find(new,nm)
    for f in t['fields']:
        if 'DESC' in f['name'].upper() or f['name'] in ('xyio',): pass
    print('FIELDS',nm,[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields']])