import mmap, re, sys, pefile, struct, bisect
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
ents=[]
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        ents.append((int(m.group(1)), m.group(2).decode('utf-8','replace'), m.group(3).decode('utf-8','replace')))
ents.sort()
addrs=[e[0] for e in ents]
byname={e[1]:e for e in ents}
dllb=open(dll,'rb').read()
pe=pefile.PE(data=dllb)
texts=[]
for s in pe.sections:
    if s.Name.startswith(b'.text') or s.Name.startswith(b'il2cpp'): texts.append((s.PointerToRawData, s.VirtualAddress, s.Misc_VirtualSize))
def find_calls(target_rva):
    out=[]
    for foff,va,sz in texts:
        dat=dllb[foff:foff+sz]
        i=0; end=sz-5
        while True:
            i=dat.find(b'\xE8', i)
            if i<0 or i>end: break
            rel=struct.unpack_from('<i', dat, i+1)[0]
            if va+i+5+rel==target_rva: out.append(va+i)
            i+=1
    return out
def enclosing(va):
    idx=bisect.bisect_right(addrs, va)-1
    if idx<0: return None
    return ents[idx]
lim=int(sys.argv[1])
for nm in sys.argv[2:]:
    if nm not in byname: print('missing', nm); continue
    rva=byname[nm][0]
    sites=find_calls(rva)
    print('===', nm, 'rva 0x%x'%rva, 'sites', len(sites))
    seen=set()
    for s in sites:
        e=enclosing(s)
        if not e: continue
        key=e[1]
        if key in seen: continue
        seen.add(key)
        print('   caller %s  @0x%x  %s' % (e[1], s, e[2][:150]))
        if len(seen)>=lim: print('   ... more'); break