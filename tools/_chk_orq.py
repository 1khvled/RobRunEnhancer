import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for d,nm in [(old,'BattleCameraModel'),(new,'orq')]:
    t=find(d,nm); print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields']: print('  ',hex(f['off']),f['type'],f['name'])
    print('  methods:')
    for m in t.get('methods',[])[:40]: print('    ',m.get('ret'),m.get('name'),m.get('params'))
    print('  props:',t.get('props'))