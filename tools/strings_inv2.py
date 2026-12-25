import re, glob, os, pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
src=root+r'\vendor\RobRunExternal\src\overlay'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
oldnames=set(t['name'].split('.')[-1] for t in old.values())
bt=chr(96)
strs=collections.Counter(); places=collections.defaultdict(set)
for fn in glob.glob(src+r'\*.c')+glob.glob(src+r'\*.h'):
    base=os.path.basename(fn)
    txt=open(fn,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"',txt):
        s=m.group(1)
        if not s or len(s)>60: continue
        words=('Data','Model','View','Entry','Game','Updater','Brain','Transform','String','Scene','Tables','Node','Now','Ref','Primitive','Dictionary')
        if s in oldnames or (re.match(r'^[A-Za-z_][A-Za-z0-9_$<>]*$',s) and s[0].isupper() and any(w in s for w in words)):
            strs[s]+=1; places[s].add(base)
print("TOTAL filter strings:",len(strs))
for s in sorted(strs):
    print(f"{s:42} x{strs[s]:<3} old={'Y' if s in oldnames else 'N'} [{','.join(sorted(places[s]))}]")
print('--- ALL strings containing backtick ---')
for fn in glob.glob(src+r'\*.c')+glob.glob(src+r'\*.h'):
    base=os.path.basename(fn); txt=open(fn,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"',txt):
        s=m.group(1)
        if bt in s and len(s)<80: print(base, repr(s))
