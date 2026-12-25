import mmap, re, sys, pefile
from capstone import *
from capstone.x86 import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
pat=sys.argv[1]
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
addrname={}; entries=[]
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        a=int(m.group(1)); nm=m.group(2).decode('utf-8','replace'); sig=m.group(3).decode('utf-8','replace')
        addrname[a]=nm
        if nm.startswith(pat): entries.append((a,nm,sig))
dllb=open(dll,'rb').read()
pe=pefile.PE(data=dllb); base=pe.OPTIONAL_HEADER.ImageBase
def rva2off(rva):
    for s in pe.sections:
        if s.VirtualAddress<=rva<s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData): return s.PointerToRawData+(rva-s.VirtualAddress)
    return None
md=Cs(CS_ARCH_X86,CS_MODE_64); md.detail=True
import struct
for rva,nm,sig in entries:
    off=rva2off(rva); data=dllb[off:off+0x1400]
    print('===', nm, 'RVA 0x%X'%rva)
    print('   sig:', sig)
    disps={}; calls=[]; imms=[]
    for ins in md.disasm(data,rva):
        if ins.mnemonic=='ret': break
        for op in ins.operands:
            if op.type==X86_OP_MEM and op.mem.base!=0:
                bn=ins.reg_name(op.mem.base)
                if bn not in ('rsp','rip'): disps.setdefault((bn,op.mem.disp),set()).add(ins.mnemonic)
            elif op.type==X86_OP_IMM and ins.mnemonic in ('mov','movss','movsd','movups','movaps') and abs(op.imm)>0x100 and op.imm<0x1000000:
                imms.append('%s:%s'%(ins.mnemonic,float(struct.unpack('<f',struct.pack('<I',op.imm & 0xffffffff))[0])))
        if ins.mnemonic=='call' and ins.operands[0].type==X86_OP_IMM:
            t=ins.operands[0].imm; calls.append(addrname.get(t,'0x%x'%t))
    for (r,d),mn in sorted(disps.items(), key=lambda x:(x[0][0],x[0][1])):
        print('   [%s%+d] %s' % (r,d,','.join(sorted(mn))))
    if calls:
        seen=set(); uc=[c for c in calls if not (c in seen or seen.add(c))]
        print('   calls:', ', '.join(uc[:20]))
    if imms: print('   imms:', ', '.join(imms[:12]))