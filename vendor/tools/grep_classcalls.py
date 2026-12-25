import re,glob,os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
for fn in sorted(glob.glob(os.path.join(root,'*.c'))+glob.glob(os.path.join(root,'*.h'))):
    if os.path.basename(fn) in ('robrun_offsets.h','robrun_sdk_offsets.h'): continue
    hits=[]
    for i,l in enumerate(open(fn,encoding='utf-8',errors='replace'),1):
        if re.search(r'\b(u_is|class_named|find_class|collect_hits|collect_candidates|find_names|class_plausible)\s*\(', l):
            hits.append((i,l.strip()))
    if hits:
        print('====',os.path.basename(fn))
        for i,l in hits: print(f'{i}: {l}')
