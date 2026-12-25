import re,glob,os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
macros=set()
for h in ['robrun_offsets.h','robrun_sdk_offsets.h']:
    for l in open(os.path.join(root,h),encoding='utf-8',errors='replace'):
        m=re.match(r'#define\s+(RR_(?:OFF|SF)_\w+)',l)
        if m: macros.add(m.group(1))
use={m:[] for m in macros}
for fn in glob.glob(os.path.join(root,'*.c'))+glob.glob(os.path.join(root,'*.h')):
    if os.path.basename(fn) in ('robrun_offsets.h','robrun_sdk_offsets.h'): continue
    for i,l in enumerate(open(fn,encoding='utf-8',errors='replace'),1):
        for m in re.findall(r'\b(RR_(?:OFF|SF)_\w+)\b',l):
            if m in use: use[m].append((os.path.basename(fn),i,l.strip()))
print('=== MACROS AND USES ===')
for m in sorted(use):
    files={}
    for f,i,l in use[m]: files.setdefault(f,[]).append(i)
    print('%-32s %s'%(m,', '.join('%s:%s'%(f,','.join(map(str,v))) for f,v in files.items())))
print('\n=== QUOTED TYPE-LIKE STRINGS ===')
names=set()
for fn in glob.glob(os.path.join(root,'*.c'))+glob.glob(os.path.join(root,'*.h')):
    txt=open(fn,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'"([A-Za-z_][A-Za-z0-9_.]{2,})"',txt):
        s=m.group(1)
        if '.' in s or (s[0].isupper() and len(s)>5 and '_' not in s):
            names.add(s)
print('\n'.join(sorted(names)))
