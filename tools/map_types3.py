import pickle, re
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def sig(t):
    return (len(t['fields']), tuple(f[0] for f in t['fields']), len(t['methods']), len(t['props']))
for oi, ni in [(4336,4337),(4334,4335),(4335,4336),(3349,3350),(3364,3365),(3451,3452),(3723,3724),(3946,3947),(5546,5547),(5556,5557),(27672,27673),(27673,27674)]:
    o=old.get(oi); n=new.get(ni)
    print('---', oi, o['name'] if o else None, '->', ni, n['name'] if n else None)
    if o and n:
        print(' old fields', len(o['fields']), 'off', [hex(f[0]) for f in o['fields']][:12])
        print(' new fields', len(n['fields']), 'off', [hex(f[0]) for f in n['fields']][:12])
        print(' offsets equal:', [f[0] for f in o['fields']] == [f[0] for f in n['fields']], ' methodcounts', len(o['methods']), len(n['methods']), 'props', len(o['props']), len(n['props']))
# print old 3345..3370 and new around same
print('=== old 3345..3370 ===')
for i in range(3345,3371):
    t=old.get(i)
    if t: print(i, t['name'], 'f', len(t['fields']), 'm', len(t['methods']), 'p', len(t['props']))
print('=== new 3345..3375 ===')
for i in range(3345,3376):
    t=new.get(i)
    if t: print(i, t['name'], 'f', len(t['fields']), 'm', len(t['methods']), 'p', len(t['props']))
