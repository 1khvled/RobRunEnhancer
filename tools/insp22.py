import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
def find_new_by_shape(fields,methods,props,kind=None):
    return [(i,t) for i,t in new.items() if len(t['fields'])==fields and len(t['methods'])==methods and len(t['props'])==props and (kind is None or t['kind']==kind)]
for nm in ['PhysicsData','BVHTreeData','PhysicsLinkedListLinksData','PhysicsStaticShapesData','PhysicsShapesData','PhysicsRegularGridData','ConstraintSolverData','PhysicsSceneModel','PhysicsBodiesModel','HitBoxesModel','RaycastModel']:
    print('=== OLD',nm)
    for oi in old_by.get(nm,[]):
        t=old[oi]; print(' ',oi,'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'kind',t['kind'],'base',t['base'],'fields:',[(hex(f['off']),f['type'][:40],f['name']) for f in t['fields'][:12]])
        cands=find_new_by_shape(len(t['fields']),len(t['methods']),len(t['props']),t['kind'])
        print('   shape cands:',[(i,x['name'],x['base'],[(hex(f['off']),f['type'][:24]) for f in x['fields'][:6]]) for i,x in cands[:10]], 'total',len(cands))
print('\nSearch new types with NativeArray in fields (f18):')
for i,t in new.items():
    if len(t['fields'])==18 and any('NativeArray' in f['type'] for f in t['fields']):
        print(i,t['name'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'first',[(hex(f['off']),f['type'][:35]) for f in t['fields'][:6]])
