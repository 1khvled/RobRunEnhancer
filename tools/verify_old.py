import re, pickle, collections, os
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
src = root + r'\vendor\RobRunExternal\src\overlay'
oldn = collections.defaultdict(list)
for i,t in old.items(): oldn[t['name'].split('.')[-1]].append(i)
macros=[]
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt=open(os.path.join(src,fn),encoding='utf-8').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((fn,m.group(1),int(m.group(2),16),m.group(3)))
ok=0;bad=[];miss=[]
for fn,name,val,com in macros:
    if name.startswith('RR_SF_'):
        miss.append((name,com,'static')); continue
    parts=com.split('.')
    cls=parts[-2]; fld=parts[-1]
    ids=oldn.get(cls,[])
    if not ids:
        miss.append((name,com,'no class')); continue
    found=False; fvals=[]
    for i in ids:
        for f in old[i]['fields']:
            if f['name'].split('.')[-1]==fld: fvals.append((i,f['off'],f['type'])); found=True
    if not found:
        # maybe field name starts with _?
        for i in ids:
            for f in old[i]['fields']:
                if f['name'].lower()==fld.lower() or f['name'].lower()=='_'+fld.lower() or f['name'].lower()=='<'+fld.lower()+'>k__backingfield':
                    fvals.append((i,f['off'],f['type'],f['name'])); found=True
    if found and any(v[1]==val for v in fvals): ok+=1
    elif found: bad.append((name,val,com,fvals))
    else: miss.append((name,com,'no field'))
print("OK",ok,"BAD",len(bad),"MISS",len(miss))
for b in bad: print("BAD ", b[0], hex(b[1]), b[2], "-> dump:", [(hex(x[1]),x[2],x[3] if len(x)>3 else '') for x in b[3]][:3])
for m in miss: print("MISS", m[0], m[1], m[2])
