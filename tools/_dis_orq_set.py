import pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
pe=pefile.PE(dll)
def dis(rva,n=500):
    off=pe.get_offset_from_rva(rva); data=pe.__data__[off:off+n*8]
    md=Cs(CS_ARCH_X86,CS_MODE_64); res=[]
    for ins in md.disasm(data,rva):
        res.append(ins)
        if ins.mnemonic in ('ret','int3'): break
        if len(res)>=n: break
    return res
for nm,rva in [('qsl',0x12E7E50),('vhw',0x12E8280),('vfjw',0x12E8090),('xqy',0x12E8460)]:
    print('=====',nm,hex(rva))
    for ins in dis(rva,220): print('  0x%X: %-7s %s'%(ins.address,ins.mnemonic,ins.op_str))