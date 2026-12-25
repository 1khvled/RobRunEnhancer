import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
old_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
new_by=collections.defaultdict(list)
for i,t in new.items(): new_by[t['name']].append(i)
def brief(tbl,i):
    t=tbl[i]; return f"#{i} {t['name']} {t['kind']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} ns={t['ns']!r}"
for nm in ['RealmModel','UserTimeModel','BattleModel','GameModel','PlayerBattleModel','TimeModel','OneShotAudioSource','RealmVersion','InitedModel','StartGameModel','LoadScreensModel','RealmUserBanModel']:
    print("OLD",nm,[(i,brief(old,i)) for i in old_by.get(nm,[])][:6])
print("\nNEW yxt"); t=new[6010]; print(brief(new,6010)); print(" fields:",[(hex(f['off']),f['type'],f['name']) for f in t['fields']]); print(" props:",[(p['type'],p['name']) for p in t['props']])
print("\nNEW arp 5881?"); 
for i,t in new.items():
    if t['name']=='arp': print(i,brief(new,i),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:15]],[(p['type'],p['name']) for p in t['props'][:10]])
print("\nNEW mwt 13086 first 20"); t=new[13086]; print(brief(new,13086)); print([(hex(f['off']),f['type'],f['name']) for f in t['fields'][:25]])
print("\nOLD BattleModel first 10"); print(brief(old,5556)); print([(hex(f['off']),f['type'],f['name']) for f in old[5556]['fields'][:10]])
print("\nGameModel fields types old:"); print([(hex(f['off']),f['type'],f['name']) for f in old[27673]['fields']]); print("old GameModel props:",[(p['type'],p['name']) for p in old[27673]['props']])
print("NEW yim props:",[(p['type'],p['name']) for p in new[5856]['props']])
