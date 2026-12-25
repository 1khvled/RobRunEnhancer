import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def showdb(d,label,dm,offs):
    t=find(d,dm)
    if not t: print(label,dm,'MISS'); return
    print('==',label,dm,t['name'],'base=',t['base'],'nf=',len(t['fields']))
    for f in t['fields']:
        if not offs or f['off'] in offs: print('  ',hex(f['off']),f['type'][:48],f['name'])
showdb(old,'OLD','SkeletonModel',None)
showdb(new,'NEW','nnd',None)
showdb(new,'NEW','nin',None)
showdb(new,'NEW','zny',[0x10,0x18,0x20,0x28,0x30,0x38])
showdb(old,'OLD','CarModel',[0xc0,0xe0,0x48,0x78])
showdb(old,'OLD','HelicopterModel',[0x70,0x90,0xe8,0x48])
showdb(old,'OLD','CarTransformModel',None)
showdb(old,'OLD','VehicleTransformModel',None)
# search old types with field Transform in CarModel
t=find(old,'CarModel')
for f in t['fields']:
    if f['off'] in (0xc0,0xe0,0x78,0x48): print('OLD Car',hex(f['off']),f['type'],f['name'])
t=find(old,'HelicopterModel')
for f in t['fields']:
    if f['off'] in (0x70,0x90,0x48,0xe8): print('OLD Heli',hex(f['off']),f['type'],f['name'])
for nm in ['VehicleTransformModel','TransformData','PositionModel','InteractPositionModel']:
    showdb(old,'OLD',nm,None)