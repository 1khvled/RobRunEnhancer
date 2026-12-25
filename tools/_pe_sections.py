import pefile
dll=r'D:\SteamLibrary\steamapps\common\Rob Run\GameAssembly.dll'
pe=pefile.PE(dll)
print('imagebase',hex(pe.OPTIONAL_HEADER.ImageBase))
for s in pe.sections:
    print(s.Name.rstrip(b'\x00'),hex(s.VirtualAddress),hex(s.Misc_VirtualSize),hex(s.SizeOfRawData),hex(s.PointerToRawData))
print('size',hex(len(pe.__data__)))