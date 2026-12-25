import re, glob, os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
macros=re.compile(r'RR_(?:OFF|SF)_[A-Z0-9_]+')
used={}
for fn in sorted(glob.glob(root+r'\*.c')):
    for i,line in enumerate(open(fn,encoding='utf-8',errors='replace'),1):
        for m in macros.findall(line):
            used.setdefault(m,[]).append((os.path.basename(fn),i,line.strip()))
for m in sorted(used):
    locs=used[m]
    print('%-32s %d uses: %s' % (m, len(locs), ', '.join('%s:%d'%(a,b) for a,b,c in locs[:6])))