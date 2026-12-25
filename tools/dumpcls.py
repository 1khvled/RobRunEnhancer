import re
p=r'C:\Users\Abdelli\Projects\RobRunEnhancer\dump_new\dump.cs'
s=open(p,encoding='utf-8',errors='replace').read()
i=s.find('// TypeDefIndex: 6568')
if i<0: print('not found'); raise SystemExit
a=s.rfind('// Namespace:',0,i)
# print lines from class header to Fields section + fields list
b=s.find('// Methods',i)
chunk=s[a:b]
lines=chunk.splitlines()
print('\n'.join(lines[:120]))
print('... total lines',len(lines))
