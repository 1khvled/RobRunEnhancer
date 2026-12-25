import sys,re
sys.path.insert(0,r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools')
from clsdis import methods_for,dis
pat=re.compile(sys.argv[1])
cls=sys.argv[2] if len(sys.argv)>2 else 'fzy'
for rva,nm,sig in methods_for(cls):
    if pat.search(nm):
        print(f'=== {nm} @0x{rva:X} {sig}')
        for x in dis(rva,60):
            print(f'  0x{x.address:X}: {x.mnemonic} {x.op_str}')
            if x.mnemonic=='ret' and x.address>rva+20: break
