import re,glob,os
base=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
txt=open(base+r'\rr_unity.c',encoding='utf-8',errors='replace').read()
aliases={m.group(1) for m in re.finditer(r'\{\s*"([^"]+)"\s*,\s*"[^"]+"\s*\}',txt)}
lits={}
for f in glob.glob(base+r'\*.c'):
    t=open(f,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'\b(?:u_is|class_named|class_has|resolve_class|resolve_camera_class|resolve_world_class|collect_hits|collect_candidates)\s*\(\s*[^,\n]+,\s*"([^"]+)"', t):
        lits.setdefault(m.group(1),set()).add(os.path.basename(f))
    for m in re.finditer(r'\b(?:resolve_class|resolve_camera_class|resolve_world_class|collect_hits|collect_candidates)\s*\(\s*"([^"]+)"', t):
        lits.setdefault(m.group(1),set()).add(os.path.basename(f))
missing={k:v for k,v in lits.items() if k not in aliases}
print('lits',len(lits),'aliases',len(aliases),'not-in-alias',len(missing))
for k,v in sorted(missing.items()): print(' ',k,sorted(v))