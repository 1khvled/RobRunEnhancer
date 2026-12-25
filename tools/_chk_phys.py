import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        nm2=t['name'].split('.')[-1]
        if nm2==nm: return t
    return None
for nm in ['nbg','lup','lhd','ljj','lot','laa','loo','lah','luc','luc`1','laa`1','loo`1']:
    t=find(new,nm)
    if not t: print(nm,'MISS'); continue
    print('NEW',t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'][:40],f['name']) for f in t['fields'][:30]])
print('---- OLD')
for nm in ['PhysicsSceneModel','PhysicsData','BVHTreeData','PhysicsStaticShapesData','PhysicsShapesData','PhysicsRegularGridData']:
    t=find(old,nm)
    if t: print('OLD',nm,'nf=',len(t['fields']),[(hex(f['off']),f['type'][:40],f['name']) for f in t['fields'][:26]])