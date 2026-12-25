import re,glob,os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay'
pats=[r'u_is\s*\([^,]+,\s*"([^"]+)"', r'class_named\s*\([^,]+,\s*"([^"]+)"', r'class_has\s*\([^,]+,\s*"([^"]+)"', r'resolve_class\s*\(\s*"([^"]+)"', r'collect_hits\s*\(\s*"([^"]+)"', r'collect_candidates\s*\(\s*"([^"]+)"', r'resolve_camera_class\s*\(\s*"([^"]+)"']
names={}
for fn in glob.glob(os.path.join(root,'*.c')):
    txt=open(fn,encoding='utf-8',errors='replace').read()
    for p in pats:
        for m in re.finditer(p,txt):
            names.setdefault(m.group(1),set()).add(os.path.basename(fn))
# also ternary forms u_is(x, cond ? "A" : "B")
for fn in glob.glob(os.path.join(root,'*.c')):
    txt=open(fn,encoding='utf-8',errors='replace').read()
    for m in re.finditer(r'u_is\s*\([^;]*?\)', txt):
        s=m.group(0)
        for q in re.findall(r'"([^"]+)"', s): names.setdefault(q,set()).add(os.path.basename(fn)+'?')
for n in sorted(names): print(f'{n:45s} {",".join(sorted(names[n]))}')
print(len(names))
