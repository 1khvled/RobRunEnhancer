import mmap, sys, re, pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
pe=pefile.PE(dll)
def find(pat):
    rrx=re.compile(pat)
    out=[]
    with open(script,'rb') as f:
        mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        for m in rx.finditer(mm):
            nm=m.group(2).decode('utf-8','replace')
            if rrx.search(nm): out.append((int(m.group(1)),nm,m.group(3).decode('utf-8','replace')))
    return out
for pat in sys.argv[1:]:
    for rva,nm,sig in find(pat):
        print('=== %s RVA 0x%X sig %s'%(nm,rva,sig))
        off=pe.get_offset_from_rva(rva)
        data=pe.__data__[off:off+0x800]
        md=Cs(CS_ARCH_X86,CS_MODE_64)
        insns=[]; got_ret=False
        for ins in md.disasm(data,rva):
            insns.append(ins)
            if ins.mnemonic=='ret':
                got_ret=True; break
            if len(insns)>400: break
        for ins in insns[-int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else -70:]:
            print('  0x%X: %-8s %s'%(ins.address,ins.mnemonic,ins.op_str))
