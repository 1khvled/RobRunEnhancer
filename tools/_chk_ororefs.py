import pickle,re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['oro','orn','orp','orl','orj','ork']:
    t=find(new,nm)
    if t: print('NEW',t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'][:50],f['name']) for f in t['fields'][:20]])
# old classes referencing BattleCameraModel
for i,t in old.items():
    refs=[f for f in t['fields'] if 'BattleCameraModel' in f['type']]
    if refs or t['name'].split('.')[-1]=='BattleCameraModel':
        print('OLDREF',t['name'],'nf=',len(t['fields']),'refs=',[(hex(f['off']),f['type'],f['name']) for f in refs],'all=',[(hex(f['off']),f['type'][:32],f['name']) for f in t['fields'][:16]])
# new classes referencing orq
for i,t in new.items():
    refs=[f for f in t['fields'] if f['type'].split('.')[-1]=='orq']
    if refs:
        print('NEWREF',t['name'],'nf=',len(t['fields']),'refs=',[(hex(f['off']),f['type'],f['name']) for f in refs])