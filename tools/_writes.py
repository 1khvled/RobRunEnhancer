import mmap, re, pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
want=set(['orq$$qsl','orq$$vhw','orq$$xqy','orq$$vfjw'])
found={}
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        nm=m.group(2).decode('utf-8','replace')
        if nm in want and nm not in found: found[nm]=(int(m.group(1)), m.group(3).decode('utf-8','replace'))
pe=pefile.PE(dll)
md=Cs(CS_ARCH_X86,CS_MODE_64)
for nm,(rva,sig) in sorted(found.items()):
    off=pe.get_offset_from_rva(rva); data=pe.__data__[off:off+0x600]
    print('###', nm, hex(rva), sig)
    for ins in md.disasm(data,rva):
        s=ins.op_str
        if ('0x' in s and ('ptr [' in s or 'xmmword ptr [' in s)) and ins.mnemonic.startswith(('mov','vmov')):
            # show only stores to base reg with displacement, not stack
            if re.search(r'\[(rbx|rcx|rdi|rsi|rax|rdx) \+ 0x[0-9a-f]+\]', s) and not s.startswith('xmm'): pass
            print('  0x%X %-8s %s' % (ins.address, ins.mnemonic, s))
        if ins.mnemonic=='ret': break