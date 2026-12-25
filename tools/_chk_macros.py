import re,glob,os
base=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
defs=set()
for f in glob.glob(base+r'\*.h')+glob.glob(base+r'\*.c'):
    txt=open(f,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'#define\s+(RR_[A-Z0-9_]+)', txt): defs.add(m.group(1))
missing={}
for f in glob.glob(base+r'\*.c')+glob.glob(base+r'\*.h'):
    txt=open(f,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'\bRR_(?:OFF|SF)_[A-Z0-9_]+\b', txt):
        if m.group(0) not in defs:
            missing.setdefault(m.group(0),set()).add(os.path.basename(f))
print('defs',len(defs),'missing',len(missing))
for k,v in sorted(missing.items()): print(k, sorted(v))