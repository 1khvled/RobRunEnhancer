import mmap, re, sys, pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
want=sys.argv[1]
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
rva=None
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        if m.group(2).decode('utf-8','replace')==want:
            rva=int(m.group(1)); sig=m.group(3).decode('utf-8','replace'); break
pe=pefile.PE(dll); off=pe.get_offset_from_rva(rva); data=pe.__data__[off:off+0x800]
md=Cs(CS_ARCH_X86,CS_MODE_64)
print('=== %s RVA 0x%X sig %s' % (want,rva,sig))
for i,ins in enumerate(md.disasm(data,rva)):
    print('0x%X: %-9s %s' % (ins.address, ins.mnemonic, ins.op_str))
    if ins.mnemonic=='ret' or i>200: break