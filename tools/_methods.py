import mmap, re, sys, pefile
from capstone import *
from capstone.x86 import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
pat = sys.argv[1] if len(sys.argv)>1 else ''
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
entries=[]; addrname={}
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        addr=int(m.group(1)); nm=m.group(2).decode('utf-8','replace'); sig=m.group(3).decode('utf-8','replace')
        addrname[addr]=nm
        if pat and nm.startswith(pat): entries.append((addr,nm,sig))
pe=pefile.PE(dll)
md=Cs(CS_ARCH_X86,CS_MODE_64); md.detail=True
for rva,nm,sig in entries:
    off=pe.get_offset_from_rva(rva); data=pe.__data__[off:off+0x900]
    print('=== %s RVA 0x%X sig %s' % (nm,rva,sig))
    disps={}; calls=[]
    for ins in md.disasm(data,rva):
        if ins.mnemonic=='ret': break
        for op in ins.operands:
            if op.type==X86_OP_MEM and op.mem.base!=0:
                bn=ins.reg_name(op.mem.base)
                if bn not in ('rsp','rip'):
                    key=(bn,op.mem.disp)
                    disps.setdefault(key,[]).append(ins.mnemonic)
        if ins.mnemonic=='call' and ins.operands[0].type==X86_OP_IMM:
            tgt=ins.operands[0].imm
            calls.append(addrname.get(tgt, '0x%x'%tgt))
    for (r,d),mn in sorted(disps.items(), key=lambda x:(x[0][0],x[0][1])):
        if d < 0: continue
        print('   [%s+0x%x] %s' % (r,d,','.join(sorted(set(mn)))))
    if calls:
        seen=set(); uc=[c for c in calls if not (c in seen or seen.add(c))]
        print('   calls: ' + ', '.join(uc[:16]))