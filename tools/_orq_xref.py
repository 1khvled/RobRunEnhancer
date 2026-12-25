import pefile, mmap, re, struct, bisect
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
targets={
 0x12E8040:'vfjd get +0x70 vec',
 0x12E8080:'vfjt set +0x70 vec',
 0xC76BE0:'vfjy get +0x48 vec',
 0xC76C60:'vfjf set +0x48 vec',
 0xAD7B20:'vfjn get +0x30 vec',
 0xAD7B10:'vfjs set +0x30 vec',
 0xA724D0:'vfjv get +0x24 vec',
 0xA724C0:'vfjl set +0x24 vec',
 0xD652A0:'vfjx get +0x3c vec',
 0xD65230:'vfjp set +0x3c vec',
 0xFA8460:'vfjq get +0x54 vec',
 0xFA8450:'vfjj set +0x54 vec',
 0x12E8030:'vfjb get +0x60 quat',
 0x12E8070:'vfjo set +0x60 quat',
 0x12E8060:'vfji get +0x14 quat',
 0x12E8270:'vfjz set +0x14 quat',
 0x7D3110:'vfqg get +0x10 float',
 0x7D3170:'vfje set +0x10 float',
 0x12E7E50:'qsl combo',
 0x12E8280:'vhw combo',
 0x12E8090:'vfjw combo',
 0x12E8460:'xqy combo',
}
pe=pefile.PE(dll)
base=pe.OPTIONAL_HEADER.ImageBase
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)"')
arr=[]
with open(root+r'\dump_new\script.json','rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm): arr.append((int(m.group(1)), m.group(2).decode('utf-8','replace')))
arr.sort(); addrs=[a for a,_ in arr]
def name_at(rva):
    i=bisect.bisect_right(addrs,rva)-1
    return arr[i][1] if i>=0 else '?'
hits={t:[] for t in targets}
for sec in pe.sections:
    nm=sec.Name.rstrip(b'\x00')
    if nm not in (b'.text', b'il2cpp'): continue
    blob=sec.get_data(); va=base+sec.VirtualAddress; n=len(blob)
    i=blob.find(b'\xe8',0)
    while i!=-1 and i+5<=n:
        # skip data inside other instructions? approximate; verify target in set
        rel=struct.unpack_from('<i',blob,i+1)[0]
        tgt=(va+i+5+rel)-base
        if tgt in targets: hits[tgt].append(va+i-base)
        i=blob.find(b'\xe8',i+1)
for t in sorted(hits, key=lambda x: targets[x]):
    hs=hits[t]; print('===',hex(t),targets[t],'raw ec8 hits',len(hs))
    seen=set()
    for r in hs:
        nm=name_at(r)
        if nm in seen: continue
        seen.add(nm); print('   ',hex(r),nm)
        if len(seen)>=12: break