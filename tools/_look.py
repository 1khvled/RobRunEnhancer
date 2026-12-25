import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d, name): return [(i,t) for i,t in d.items() if t['name'].split('.')[-1]==name]
for nm in ['LookDirectionModel','InVehicleModel','WeaponModel','CrouchModel','BattleStanceModel','PlayerBattleModel','BattleCharacterStateModel','SkeletonModel']:
    for i,t in find(old,nm):
        print('OLD',nm,i,t['name'],t['kind'],'base=',t['base'])
        for k,f in enumerate(t['fields']): print('  o%2d %-6s %-42s %s' % (k,hex(f['off']),f['type'][:42],f['name']))
for nm in ['nwq','ncx','ney','sef','sya','nbc','sfc','nnd']:
    for i,t in find(new,nm):
        print('NEW',nm,i,t['name'],t['kind'],'base=',t['base'])
        for k,f in enumerate(t['fields']): print('  n%2d %-6s %-42s %s' % (k,hex(f['off']),f['type'][:42],f['name']))