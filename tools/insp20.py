import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
new_by=collections.defaultdict(list)
for i,t in new.items(): new_by[t['name']].append(i)
def brief(tbl,i):
    t=tbl[i]; return f"#{i} {t['name']} {t['kind']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} ns={t['ns']!r}"
for nm in ['ConstraintSolverData','PlayerBattleModel','TimeModel','PlayerRotationInputModel','PlayerMovementInputModel','BattleInputModel','PlayerBattleData','PlayerEntityModel','PlotEntityModel']:
    print("OLD",nm,[(i,brief(old,i)) for i in old_by.get(nm,[])])
for i in [1681,1682,3723,3724,3725,32257,32258,28465,28466]:
    if i in old: print("OLD",brief(old,i),'first',[(hex(f['off']),f['type'],f['name']) for f in old[i]['fields'][:3]])
    if i in new: print("NEW",brief(new,i),'first',[(hex(f['off']),f['type'],f['name']) for f in new[i]['fields'][:3]])
print("\nold ConstraintSolverData fields:")
for i in old_by.get('ConstraintSolverData',[]):
    print(brief(old,i)); print([(hex(f['off']),f['type'],f['name']) for f in old[i]['fields']])
print("\nnew pzt fields:"); print(brief(new,32258)); print([(hex(f['off']),f['type'],f['name']) for f in new[32258]['fields']])
print("\nold PlayerRotationInputModel:"); 
for i in old_by.get('PlayerRotationInputModel',[]): print(brief(old,i),[(hex(f['off']),f['type'],f['name']) for f in old[i]['fields']])
print("old BattleInputModel:"); 
for i in old_by.get('BattleInputModel',[]): print(brief(old,i),[(hex(f['off']),f['type'],f['name']) for f in old[i]['fields'][:8]])
print("old TimeModel:"); 
for i in old_by.get('TimeModel',[]): print(brief(old,i),[(hex(f['off']),f['type'],f['name']) for f in old[i]['fields'][:8]])
