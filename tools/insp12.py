import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
o = old[5546]; n = new[6552]
print("OLD BattleEntitiesModel full fields:")
for k,f in enumerate(o['fields']): print(f" [{k:2}] {hex(f['off'])} {f['type'][:60]:60} {f['name']}")
print("OLD props:", [p['name'] for p in o['props']])
print("OLD methods:", [(m['ret'][:20],m['name']) for m in o['methods']])
print()
print("NEW fzy full fields:")
for k,f in enumerate(n['fields']): print(f" [{k:2}] {hex(f['off'])} {f['type'][:60]:60} {f['name']}")
print("NEW fzy props:", [(p['type'],p['name']) for p in n['props']])
print("NEW fzy methods:", [(m['ret'][:20],m['name']) for m in n['methods']])
print()
# All classes whose base or ifaces mention fxm, or that have fxm in fields
print("NEW subclasses/refs of fxm:")
for i,t in new.items():
    if t['base']=='fxm' or 'fxm' in t['ifaces']: print("  derives", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
    for f in t['fields']:
        if f['type']=='fxm' or ('<fxm' in f['type'] or 'fxm>' in f['type']): print("  fieldref", i, t['name'], hex(f['off']), f['type'], f['name'])
print()
# look at dump raw for fxm declaration
lines = open(root + r'\dump_new\dump.cs', encoding='utf-8').read().split('\n')
for i,l in enumerate(lines):
    if l.startswith('public class fxm ') or l.startswith('public abstract class fxm ') or l.startswith('public class fzy '):
        print('\n'.join(x[:150] for x in lines[i:i+14])); print('...')
