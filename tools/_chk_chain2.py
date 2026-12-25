import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['fzy','fxm','sfc','sfk','pzt','orq','ppi','sfg','xpe','arw','aan<bool>','aae<bool>','sfh','irf']:
    t=find(new,nm)
    if not t: print(nm,'MISS'); continue
    print('TYPE',nm,'base=',t.get('base'),'ifaces=',t.get('ifaces'),'kind=',t.get('kind'),'nf=',len(t['fields']),[(hex(f['off']),f['type'][:48],f['name']) for f in t['fields'][:10]])