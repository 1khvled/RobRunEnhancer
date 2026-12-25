import re, glob, os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
for fn in sorted(glob.glob(root+r'\*.c')):
    txt=open(fn,encoding='utf-8',errors='replace').read()
    lits=re.findall(r'"([^"\n]{1,80})"', txt)
    cand=[l for l in lits if re.match(r'^[A-Za-z_<>`0-9.\[\]]+$', l) and any(c.isupper() for c in l) and ' ' not in l]
    # filter obvious format strings / paths
    cand=[l for l in cand if not l.startswith(('%','\\')) and ':' not in l]
    if cand:
        from collections import Counter
        c=Counter(cand)
        print('===', os.path.basename(fn))
        print('  ' + ', '.join('%s(%d)'%(k,v) if v>1 else k for k,v in sorted(c.items())))