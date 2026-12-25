import mmap, json, sys, re, pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
_entries=None

def load_entries():
    global _entries
    if _entries is not None: return _entries
    out=[]
    rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
    with open(script,'rb') as f:
        mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        for m in rx.finditer(mm):
            out.append((int(m.group(1)), m.group(2).decode('utf-8','replace'), m.group(3).decode('utf-8','replace')))
        mm.close()
    _entries=out
    return out

if __name__=='__main__':
    pe=pefile.PE(dll)
    entries=load_entries()
    for pat in sys.argv[1:]:
        rx=re.compile(pat)
        print('======== PATTERN',pat)
        for rva,nm,sig in entries:
            if not rx.search(nm): continue
            try:
                off=pe.get_offset_from_rva(rva)
            except Exception as ex:
                print(nm,'bad rva'); continue
            data=pe.__data__[off:off+256]
            md=Cs(CS_ARCH_X86,CS_MODE_64)
            print('--- %s RVA 0x%X sig %s'%(nm,rva,sig))
            for ins in md.disasm(data,rva):
                print('  0x%X: %-8s %s'%(ins.address,ins.mnemonic,ins.op_str))
                if ins.mnemonic in ('ret','int3') or (ins.mnemonic=='jmp' and not ins.op_str.startswith('0x')):
                    break
