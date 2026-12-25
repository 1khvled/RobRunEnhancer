import re, os, collections, pickle, glob
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
src = root + r'\vendor\RobRunExternal\src\overlay'
used=set()
for fn in glob.glob(src+r'\*.c'):
    txt=open(fn,encoding='utf-8',errors='replace').read()
    used |= set(re.findall(r'\bRR_(?:OFF|SF)_[A-Z0-9_]+\b', txt))
macros=[]
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt=open(os.path.join(src,fn),encoding='utf-8').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((fn,m.group(1),int(m.group(2),16),m.group(3)))
by=collections.defaultdict(list)
for fn,nm,val,com in macros:
    if nm not in used: continue
    parts=com.split('.')
    cls=parts[-2]; fld=parts[-1]
    by[cls].append((nm,val,fld))
for cls in sorted(by):
    print(f"{cls}:")
    for nm,val,fld in by[cls]: print(f"   {nm:32} {hex(val):>7}  {fld}")
print("\nTOTAL used macros:",sum(len(v) for v in by.values()),"classes:",len(by))
