import mmap, re, json, sys, pefile
from capstone import *
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'

def find_methods(pattern):
    out=[]
    with open(script,'rb') as f:
        mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        pat=pattern.encode()
        n=len(pat); pos=0
        while True:
            i=mm.find(pat,pos)
            if i<0: break
            pos=i+1
            # find enclosing object bounds: nearest '{' before i, '}' after i
            a=mm.rfind(b'{', max(0,i-600), i)
            b=mm.find(b'}', i)
            if a<0 or b<0: continue
            chunk=mm[a:b+1].decode('utf-8','replace')
            try:
                # chunk may include outer brace? find first {
                obj=json.loads(chunk)
                out.append(obj)
            except Exception as e:
                # try from '{' after previous }
                pass
        mm.close()
    return out

def pe_map(rva):
    pe=pefile.PE(dll)
    off=pe.get_offset_from_rva(rva)
    return pe,off

def disasm_rva(rva, maxbytes=300, nins=100):
    pe,off=pe_map(rva)
    with open(dll,'rb') as f:
        f.seek(off); code=f.read(maxbytes)
    md=Cs(CS_ARCH_X86,CS_MODE_64); md.detail=False
    return list(md.disasm(code, rva))[:nins]

if __name__=='__main__':
    pat=sys.argv[1]
    limit=int(sys.argv[2]) if len(sys.argv)>2 else 300
    nins=int(sys.argv[3]) if len(sys.argv)>3 else 120
    ms=find_methods(pat)
    print('found',len(ms))
    for m in ms[:10]:
        print('M',m.get('Address'),m.get('Name'),m.get('Signature'))
    if ms:
        for ins in disasm_rva(ms[0]['Address'], limit, nins):
            print('0x%X: %-8s %s'%(ins.address, ins.mnemonic, ins.op_str))
