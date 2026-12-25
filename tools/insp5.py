import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
o = old[3364]; n = new[3365]
print("OLD WorldEntitiesModel first 20 fields:")
for f in o['fields'][:20]: print("  ", hex(f[0]), f[1], '|', f[3][:100])
print("NEW lgg first 20 fields:")
for f in n['fields'][:20]: print("  ", hex(f[0]), f[1], '|', f[3][:100])
print("old 3364 statics count:", sum(1 for f in o['fields'] if 'static' in f[3]))
print("new lgg statics count:", sum(1 for f in n['fields'] if 'static' in f[3]))
print("\nOLD BattleCharacterModel? idx 4336 header:", old[4336]['header'][:90], 'f',len(old[4336]['fields']),'m',len(old[4336]['methods']),'p',len(old[4336]['props']))
print("NEW sqq 4337 header:", new[4337]['header'][:90], 'f',len(new[4337]['fields']),'m',len(new[4337]['methods']),'p',len(new[4337]['props']))
# check fzy method signature names/counts vs old BattleEntitiesModel
print("\nOLD 5546 methods count", len(o:=old[5546]['methods']), "NEW fzy methods count", len(new[6552]['methods']))
print("old 5546 last 10 methods:", [(m[0][:25],m[1]) for m in old[5546]['methods'][-10:]])
print("new 6552 methods:", [(m[0][:25],m[1]) for m in new[6552]['methods']])
