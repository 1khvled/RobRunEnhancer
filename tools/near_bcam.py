import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
ob=collections.defaultdict(list); nb=collections.defaultdict(list)
for i,t in old.items(): ob[t['name']].append(i)
for i,t in new.items(): nb[t['name']].append(i)
names=['DebugReplicationDataBytesView','DebugReplicationPacketsBytesUpdater','DebugReplicationPacketsBytesView','BattleCameraModel','BattleCameraModelUpdater','CameraAnimationUpdater','LeftShoulderViewInputUpdater','BollardActiveModel']
for nm in names: print(nm,'OLD',ob.get(nm),'NEW',nb.get(nm))
print('old 7945..7990:')
for i in range(7945,7991):
    if i in old: t=old[i]; print(i,t['name'],t['kind'],'f%d m%d p%d'%(len(t['fields']),len(t['methods']),len(t['props'])))
print('new 9730..9810:')
for i in range(9730,9811):
    if i in new: t=new[i]; print(i,t['name'],t['kind'],'f%d m%d p%d'%(len(t['fields']),len(t['methods']),len(t['props'])), 'base',t['base'][:20])
