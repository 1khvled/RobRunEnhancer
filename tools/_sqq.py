import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d, name):
    return [(i,t) for i,t in d.items() if t['name'].split('.')[-1]==name]
for nm in ['BattleCharacterModel']:
    for i,t in find(old,nm):
        print('OLD', i, t['name'])
        for k,f in enumerate(t['fields']):
            if 'Look' in f['name'] or 'look' in f['type'] or 'Skeleton' in f['name'] or 'InVehicle' in f['name'] or 'StateModel' in f['name'] or 'PlayerBattle' in f['name']: print('  o%3d %-6s %-50s %s' % (k,hex(f['off']),f['type'],f['name']))
print('--- new sqq')
for i,t in find(new,'sqq'):
    print('NEW', i, t['name'])
    for k,f in enumerate(t['fields']): print('  n%3d %-6s %-50s %s' % (k,hex(f['off']),f['type'],f['name']))