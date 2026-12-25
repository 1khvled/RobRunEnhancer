import re,glob,os,pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
ov=os.path.join(root,'vendor','RobRunExternal','src','overlay')
src=open(os.path.join(ov,'rr_unity.c'),encoding='utf-8',errors='replace').read()
aliases=dict(re.findall(r'\{\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\}',src))
old,new=pickle.load(open(os.path.join(root,'tools','types2.pkl'),'rb'))
newnames=set(t['name'].split('.')[-1] for t in new.values())
used=set()
for p in glob.glob(os.path.join(ov,'*.c')):
    txt=open(p,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'(?:u_is|class_named)\s*\(\s*[^,]+,\s*"([^"]+)"',txt): used.add(m.group(1))
    for m in re.finditer(r'\?\s*"([^"]+)"\s*:\s*"([^"]+)"',txt):
        pass
print('ALIASES',len(aliases))
for n in sorted(used):
    rn=aliases.get(n,n)
    ok = rn in newnames or any(rn.split('`')[0] in x for x in newnames if rn.endswith('`1'))
    # framework types check exact
    print(('OK ' if (rn in newnames) else '?? '), n, '->', rn)
# alias targets not found in new pkl names
print('--- alias targets not exact in new pkl:')
for k,v in aliases.items():
    if v not in newnames: print(' ',k,'->',v)