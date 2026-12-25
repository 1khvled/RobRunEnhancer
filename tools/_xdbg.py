import pefile, struct
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
dllb=open(dll,'rb').read()
pe=pefile.PE(data=dllb)
for s in pe.sections: print(s.Name, hex(s.PointerToRawData), hex(s.VirtualAddress), hex(s.Misc_VirtualSize), hex(s.SizeOfRawData))
print('test target 0x67b540')
tgt=0x67b540
for s in pe.sections:
    dat=dllb[s.PointerToRawData:s.PointerToRawData+s.Misc_VirtualSize]
    cnt=0; i=0
    while True:
        i=dat.find(b'\xE8', i)
        if i<0 or i>len(dat)-5: break
        rel=struct.unpack_from('<i',dat,i+1)[0]
        if s.VirtualAddress+i+5+rel==tgt: cnt+=1
        i+=1
    if cnt: print(s.Name, cnt)
# check FF 15 indirect? print first bytes around target uses? search 4-byte address