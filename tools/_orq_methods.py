import mmap,re,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
rx=re.compile(rb'"Address": (\d+),\s*"Name": "(orq\$\$[^"]+)",\s*"Signature": "([^"]*)"')
with open(script,'rb') as f:
    mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    for m in rx.finditer(mm):
        print(m.group(1).decode(), m.group(2).decode(), '|', m.group(3).decode()[:160])