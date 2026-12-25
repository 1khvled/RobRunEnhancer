import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def show(d,tag,nm,exact=True):
    for i,t in d.items():
        b=t['name'].split('.')[-1]
        if (b==nm) if exact else (b.startswith(nm)):
            print(tag,i,t['name'],t['kind'],'base=',t['base'])
            for k,f in enumerate(t['fields'][:14]): print('   %s%-2d %-6s %-40s %s' % (tag[0].lower(),k,hex(f['off']),f['type'][:40],f['name']))
for nm in ['PhysicsLinkedListData','PhysicsLinkedListLinksData','PhysicsShapeLinkedListData','PhysicsShapesData','PhysicsStaticShapesData','PhysicsRegularGridData','PhysicsData','PhysicsSceneModel','BVHTreeData']:
    show(old,'OLD',nm)
print('======== NEW laa/loo/lah/laa`1 etc')
for pre in ['laa','loo','lah']:
    for i,t in new.items():
        b=t['name'].split('.')[-1]
        if b==pre or b.startswith(pre+chr(96)) or b.startswith(pre+'<'):
            print('NEW',i,t['name'],t['kind'],'base=',t['base'])
            for k,f in enumerate(t['fields'][:14]): print('   n%-2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))
print('======== NEW acd')
show(new,'NEW','acd')
print('======== OLD EnumItem')
show(old,'OLD','EnumItem')