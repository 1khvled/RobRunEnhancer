import re,struct,sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
path = root + r'\dump_27672270\dump.cs'
dll = open(root + r'\dump_27672270\GameAssembly.dll','rb').read() if __import__('os').path.exists(root + r'\dump_27672270\GameAssembly.dll') else None
# find PE sections from either dumped dll here or vendor copy
import os
for cand in ['dump_27672270\\GameAssembly.dll','dump_27672270\\GameAssembly.orig.dll', r'C:\Program Files (x86)\Steam\steamapps\common\ROB RUN\GameAssembly.dll']:
    p = root+'\\'+cand if not cand.startswith('C:') else cand
    if os.path.exists(p): dllp=p; break
else: dllp=None
print('dll',dllp)
dll = open(dllp,'rb').read() if dllp else None
pe = struct.unpack_from('<I', dll, 0x3c)[0] if dll else 0
def rva2off(rva):
    nsec = struct.unpack_from('<H', dll, pe+6)[0]
    optsz = struct.unpack_from('<H', dll, pe+20)[0]
    sec = pe+24+optsz
    for i in range(nsec):
        va, vsz, raw, ptr = struct.unpack_from('<IIII', dll, sec+i*40+12-4) # wrong layout; fix below
    return None
# correct section parse
def r2o(rva):
    nsec = struct.unpack_from('<H', dll, pe+6)[0]
    optsz = struct.unpack_from('<H', dll, pe+20)[0]
    sec = pe+24+optsz
    for i in range(nsec):
        o = sec+i*40
        vsz, va, rsz, ptr = struct.unpack_from('<IIII', dll, o+8)
        if va <= rva < va+max(vsz,rsz): return rva-va+ptr
    return None
want = int(sys.argv[1])
rx = re.compile(r'// TypeDefIndex: (\d+)')
on=False; block=[]
with open(path,'r',encoding='utf-8',errors='replace') as f:
    for line in f:
        m=rx.search(line)
        if m and ('class ' in line or 'struct ' in line or 'enum ' in line or 'interface ' in line):
            if on: break
            on = int(m.group(1))==want
        if on: block.append(line.rstrip())
print('block lines',len(block))
# print property/method lines mentioning names from argv[2:]
names = sys.argv[2:]
for i,l in enumerate(block):
    if any(n in l for n in names):
        print(i, l[:200])
        # print RVA line before
        for j in range(max(0,i-4),i):
            if 'RVA:' in block[j]: print('    ',block[j].strip())
print('--- first 40 bytes-ish getters: scan for mov rax,[rcx+0x20/0x28]; ret patterns near zdd getter?')
