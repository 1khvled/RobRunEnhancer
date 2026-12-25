import re,mmap
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
want={0x7115f40,0x711b220,0x711bba0,0x711bd90,0x68d3980,0x710b8e0,0x711bb00,0x7dbf00,0x12e7a70,0x67a870,0x67b540,0x67b880}
rx=re.compile(rb'"Address": (\d+),\s*"Name": "([^"]+)",\s*"Signature": "([^"]*)"')
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        a=int(m.group(1))
        if a in want:
            print(hex(a), m.group(2).decode(), '|', m.group(3).decode()[:220])