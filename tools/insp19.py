import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
def brief(tbl,i):
    t=tbl[i]; return f"#{i} {t['name']} {t['kind']} base={t['base']} ifaces={t['ifaces'][:2]} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} ns={t['ns']!r}"
for nm in ['PhysicsSceneModel','PhysicsBodiesModel','PlayerEntityModel','PlotEntityModel','WorldEntitiesModel','PhysicsBodiesModel','ReadOnlyDictionaryNonAlloc','EntityModel','IEntityModel']:
    print("OLD",nm)
    for i in old_by.get(nm,[]): print("  ",brief(old,i), [(hex(f['off']),f['type'],f['name']) for f in old[i]['fields'][:5]])
print("\nNEW nbg 3728:"); t=new[3728]; print(brief(new,3728)); print([(hex(f['off']),f['type'],f['name']) for f in t['fields']]); print("props",[(p['type'],p['name']) for p in t['props']])
for nm in ['zbp','mwt','tqf','tbt','lgp','tzn','bvp','nsw','pzt','ozj','ppi','nww','zrp','zjx','llh','wwo','nbc','tqf']:
    ids=[i for i,t in new.items() if t['name']==nm]
    for i in ids: print(nm, brief(new,i), [(hex(f['off']),f['type'],f['name']) for f in new[i]['fields'][:4]])
