import mmap, json, sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
script=root+r'\dump_new\script.json'
def find(pattern):
    out=[]
    with open(script,'rb') as f:
        mm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        pat=pattern.encode(); pos=0
        while True:
            i=mm.find(pat,pos)
            if i<0: break
            pos=i+1
            a=mm.rfind(b'{', max(0,i-700), i); b=mm.find(b'}', i)
            if a<0 or b<0: continue
            try: out.append(json.loads(mm[a:b+1].decode('utf-8','replace')))
            except Exception: pass
        mm.close()
    return out
for pat in sys.argv[1:]:
    ms=find(pat)
    print('==== %s (%d)'%(pat,len(ms)))
    for m in ms:
        print('%8d 0x%X %-18s %s'%(m.get('Address',0),m.get('Address',0),m.get('Name',''),m.get('Signature','')))
