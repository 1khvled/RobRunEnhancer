import sys,re
sys.path.insert(0,r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools')
from clsdis import methods_for, dis
from capstone import *
cls=sys.argv[1]
for rva,nm,sig in methods_for(cls):
    ins=dis(rva,40)
    # simple getter: mov rax,[rcx+X]; ret  OR mov eax,[rcx+X]; ret / movss xmm0,[rcx+X]
    if len(ins)<=6:
        s=' ; '.join(f'{x.mnemonic} {x.op_str}' for x in ins)
        if re.search(r'\[rcx \+ 0x[0-9a-f]+\]', s) or len(ins)<=2:
            print(f'{nm[4:]:14s} {sig.split("(")[0].replace("_o*",""):30s} | {s}')
