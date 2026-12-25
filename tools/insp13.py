import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
byname=collections.defaultdict(list)
for i,t in new.items(): byname[t['name']].append(i)
dups={k:v for k,v in byname.items() if len(v)>1}
print("new types",len(new),"unique names",len(byname),"dup names",len(dups),"max dup",max((len(v) for v in dups.values()),default=0))
print("name collisions affecting fzy field types:")
for nm in "zbp mwt lgg ndi qb bvp tzn nbc tzv njv nsw pzt zfh nsh tqf ozj ppi nww lgp tbt nbg zrp zjx llh wwo fzy fzx fxm fir orq ood fzg qfa CinemachineBrain".split():
    ids=byname.get(nm,[])
    desc=", ".join(f"#{i} {new[i]['kind']} f{len(new[i]['fields'])} m{len(new[i]['methods'])} p{len(new[i]['props'])} base={new[i]['base']}" for i in ids)
    print(f"  {nm}: {desc}")
print()
print("ALL kinds for fxm etc raw:")
for nm in ['fxm','qfa','lgg','ndi','pzt','mwt','zbp','ozj','fir','orq','ood','fzg']:
    for i in byname.get(nm,[]):
        print("  ",nm,i,new[i]['header'][:150])
print()
# old interfaces shapes
def showold(nm):
    for i,t in old.items():
        if t['name'].split('.')[-1]==nm:
            print("OLD",nm,i,t['kind'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'base',t['base'],'ifaces',t['ifaces'][:4], 'ns',t['ns'])
for nm in ['IBattleEntitiesModel','ClientCharacterSlotsModel','PhysicsSceneModel','PlayerBattleModel','InventoryModels','IReplicationGridLayers']:
    showold(nm)
