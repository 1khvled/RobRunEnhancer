import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
for i in range(27630, 27685):
    t=old.get(i)
    if t: print(i, t['name'], 'ns=', t['ns'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
print('--- new same range ---')
for i in range(27630, 27685):
    t=new.get(i)
    if t: print(i, t['name'], 'ns=', t['ns'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
print('--- old types near 5500..5560')
for i in range(5500, 5560):
    t=old.get(i)
    if t: print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
print('--- new types 6545..6572')
for i in range(6545, 6573):
    t=new.get(i)
    if t: print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
print('--- new types near 9775..9800')
for i in range(9775, 9801):
    t=new.get(i)
    if t: print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [hex(f[0]) for f in t['fields']][:10])
