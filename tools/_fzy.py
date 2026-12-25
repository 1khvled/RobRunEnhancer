import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def byname(d,name):
    for i,t in d.items():
        if t['name'].split('.')[-1]==name: return i,t
    return None,None
for nm in ['BattleEntitiesModel','PhysicsSceneModel','PhysicsData']:
    oi,ot=byname(old,nm); ni,nt=byname(new, {'BattleEntitiesModel':'fzy','PhysicsSceneModel':'nbg','PhysicsData':'lup'}[nm])
    print('===',nm, oi, '->', ni, nt['name'])
    of={f['name']:f for f in ot['fields']}
    for k,f in enumerate(nt['fields']):
        print('  new f%3d %-7s %-42s %s' % (k, hex(f['off']), f['type'], f['name']))
    print('  OLD:')
    for k,f in enumerate(ot['fields'][:40]):
        print('  old f%3d %-7s %-42s %s' % (k, hex(f['off']), f['type'], f['name']))