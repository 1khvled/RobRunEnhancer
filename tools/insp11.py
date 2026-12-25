import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
oldn = collections.defaultdict(list); newn = collections.defaultdict(list)
for i,t in old.items(): oldn[t['name'].split('.')[-1]].append(i)
for i,t in new.items(): newn[t['name']].append(i)
def showf(tbl,i,n=40,full=False):
    t=tbl[i]
    print(f"=== {'OLD' if tbl is old else 'NEW'} #{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t['base']} ifaces={t['ifaces']}")
    for k,f in enumerate(t['fields'][:n]):
        print(f"  [{k:2}] {hex(f['off'])} {f['type'][:46]:46} {f['name'][:38]}{' S' if f['static'] else ''}")
    if len(t['fields'])>n: print("   ...")
for nm in ['InventoryModels','WorldSettingsOverrideModel','EntitiesParamsModel','SettlementModel','PhysicsBodiesModel','LocationDescriptionEntitiesModel']:
    for i in oldn[nm][:1]: showf(old,i,12)
print("\n\n#### NEW lgg vs OLD WorldEntitiesModel")
showf(old,3364,16); showf(new,3365,16)
print("\n\n#### NEW fzy full")
showf(new,6552,40)
print("\n\n#### NEW fzm? candidates small classes")
for nm in ['zbp','mwt','nsw','tqf','ozj','ppi','nww','lgp','tbt','nbg','zrp','zjx','llh','npr','fjj','seg']:
    for i in newn.get(nm,[]): showf(new,i,8)
