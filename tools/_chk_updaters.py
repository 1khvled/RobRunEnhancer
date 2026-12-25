import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,n=40):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields'][:n]: print('  ',hex(f['off']),f['type'][:58],f['name'])
for d,lbl,nms in [(old,'OLD',['BattleEntitiesUpdater','BattleAimTargetUpdater','AimTargetModel','BattleModel','WorldEntitiesModel','GameModel','Game','UnityEntry']),
                  (new,'NEW',['fzc','ood','fir','fzg','lgg','yim','yiu','pkl'])]:
    for nm in nms:
        t=find(d,nm)
        if nr:= (t is not None): pass
        show(d,nm, 24 if nm not in ('fzg','lgg') else 260)