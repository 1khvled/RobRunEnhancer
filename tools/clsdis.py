import mmap, json, sys, re, pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
pe=pefile.PE(dll)
def methods_for(cls):
    rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
    out=[]
    with open(script,'rb') as f:
        mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        for m in rx.finditer(mm):
            nm=m.group(2).decode()
            if nm.startswith(cls+'$$'):
                out.append((int(m.group(1)),nm,m.group(3).decode()))
        mm.close()
    return out
def dis(rva, n=120):
    off=pe.get_offset_from_rva(rva)
    data=pe.__data__[off:off+n*8]
    md=Cs(CS_ARCH_X86,CS_MODE_64); res=[]
    for ins in md.disasm(data,rva):
        res.append(ins)
        if ins.mnemonic in ('ret','int3'): break
        if len(res)>=n: break
    return res
if __name__=='__main__':
    cls=sys.argv[1]
    mode=sys.argv[2] if len(sys.argv)>2 else 'scan'
    ms=methods_for(cls)
    if mode=='list':
        for rva,nm,sig in ms: print(hex(rva),nm,sig)
    elif mode=='scan':
        pat=re.compile(sys.argv[3]) if len(sys.argv)>3 else None
        for rva,nm,sig in ms:
            if pat and not pat.search(nm): continue
            ins=dis(rva)
            hits=[]
            for x in ins:
                if 'rcx' in x.op_str and ('0x' in x.op_str or re.search(r'\[(r|e)?[a-z0-9]+\s*\+', x.op_str)):
                    hits.append(f'{x.mnemonic} {x.op_str}')
            print(f'--- {nm} @0x{rva:X} sig={sig} ins={len(ins)}')
            if len(ins)<=40:
                for x in ins: print(f'   0x{x.address:X}: {x.mnemonic} {x.op_str}')
            else:
                print('   hits:', '; '.join(hits[:25]))
    elif mode=='dis':
        rx=re.compile(sys.argv[3])
        for rva,nm,sig in ms:
            if not rx.search(nm): continue
            print(f'=== {nm} @0x{rva:X} sig={sig}')
            for x in dis(rva, 300): print(f'   0x{x.address:X}: {x.mnemonic} {x.op_str}')
