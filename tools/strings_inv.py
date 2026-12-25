import re, glob, os, pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
src=root+r'\vendor\RobRunExternal\src\overlay'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
oldnames=set(t['name'].split('.')[-1] for t in old.values())
strs=collections.Counter(); places=collections.defaultdict(set)
for fn in glob.glob(src+r'\*.c')+glob.glob(src+r'\*.h'):
    base=os.path.basename(fn)
    txt=open(fn,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"',txt):
        s=m.group(1)
        if s in oldnames or (re.match(r'^[A-Za-z_][A-Za-z0-9_>]*$',s) and s[0].isupper()):
            strs[s]+=1; places[s].add(base)
print("TOTAL unique strings:",len(strs))
for s in sorted(strs):
    print(f"{s:42} x{strs[s]:<3} old={'Y' if s in oldnames else 'N'} [{','.join(sorted(places[s]))}]")
