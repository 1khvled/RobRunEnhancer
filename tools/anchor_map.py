import pickle, collections, bisect
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list); new_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name']].append(i)
for i,t in new.items(): new_by[t['name']].append(i)
anchors=[]
for nm,ois in old_by.items():
    if len(ois)==1 and len(new_by.get(nm,[]))==1:
        oi=ois[0]; ni=new_by[nm][0]
        if old[oi]['kind']==new[ni]['kind']:
            anchors.append((oi,ni,nm))
anchors.sort()
# check monotonic
bad=[(a,b) for a,b in zip(anchors,anchors[1:]) if b[1]<=a[1]]
print('anchors',len(anchors),'nonmonotonic',len(bad),'first bad',bad[:5])
# longest increasing subsequence filter? print shifts
for oi,ni,nm in anchors:
    pass
# anchors nearest around interesting old idx
def show(oi, radius=3):
    pos=bisect.bisect_left([a[0] for a in anchors], oi)
    print('--- old idx',oi,'anchors around:')
    for a in anchors[max(0,pos-radius):pos+radius]:
        print('   OLD#%d -> NEW#%d shift=%+d %s (%s)'%(a[0],a[1],a[1]-a[0],a[2],old[a[0]]['kind']))
used=[('UnityEntry',27640),('Game',27672),('GameModel',27673),('BattleModel',5556),('BattleEntitiesModel',5546),('BattleEntitiesUpdater',5553),('BattleCameraModel',7965),('AimTargetModel',5536),('BattleAimTargetUpdater',7828)]
for nm,oi in used:
    print('\n====',nm,oi)
    show(oi,4)
    for i in range(max(0,oi-3),oi+5):
        t=old[i]; print('  OLD#%d %s %s f%d m%d p%d'%(i,t['name'],t['kind'],len(t['fields']),len(t['methods']),len(t['props'])))
