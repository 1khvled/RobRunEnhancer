import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for i,t in old.items():
    if 'BattleEntities' in t['name'] or t['name']=='IBattleEntitiesModel':
        print(i,t['name'],t['kind'],'base',t['base'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'ifaces',t.get('ifaces'))
print('--- new fxm implementors')
for i,t in new.items():
    if t['base'].split('.')[-1]=='fxm' or 'fxm' in str(t.get('ifaces','')):
        print(i,t['name'],t['kind'],t['base'],len(t['fields']),len(t['methods']),t.get('ifaces'))
for i in range(7440,7460):
    if i in new: print('new',i,new[i]['name'],new[i]['kind'],len(new[i]['fields']),len(new[i]['methods']),new[i]['base'])
