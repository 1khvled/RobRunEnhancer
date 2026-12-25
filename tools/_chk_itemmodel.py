import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for dll,lbl,pats in [('dump\\dump.cs','OLD',['interface IInventoryItemModel','IInventoryItemModel']),('dump_new\\dump.cs','NEW',['interface nkf',' nkf'])]:
    data=open(root+'\\'+dll,encoding='utf-8',errors='replace').read()
    for pat in pats:
        ms=list(re.finditer(re.escape(pat),data))
        print('==',lbl,pat,len(ms))
        for m in ms[:14]:
            s=data.rfind(chr(10),0,m.start()); line=data[s+1:data.find(chr(10),m.start())]
            print('   ',line[:170])