import json, os, time
p=r'C:\Users\Abdelli\Projects\RobRunEnhancer\dump_new\script.json'
print('size',os.path.getsize(p))
with open(p,'r',encoding='utf-8') as f:
    head=f.read(2000)
print(head[:2000])
