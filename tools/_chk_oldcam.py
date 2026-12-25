import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['BattleCameraModel']:
    t=find(old,nm)
    if t:
        print('OLD',t['name'],'base=',t.get('base'),'kind=',t.get('kind'))
        for f in t['fields']: print('   ',hex(f['off']),f['type'][:64],f['name'])
# also check new orq base chain
t=find(new,'orq')
print('NEW orq base=',t.get('base'))
b=t.get('base')
while b:
    bt=find(new,b.split('.')[-1]);
    if not bt: break
    print('  base',bt['name'],[(hex(f['off']),f['type'],f['name']) for f in bt['fields'][:10]])
    b=bt.get('base')