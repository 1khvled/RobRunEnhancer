import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,lim=40):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields'][:lim]: print('  ',hex(f['off']),f['type'][:55],f['name'])
for d,lbl,nms in [(old,'OLD',['VehicleTransformModel','CharacterTransformModel','SkeletonConfig','SkeletonModel']), (new,'NEW',['nin','nvp','vwf','nnd','nwq','dix','tzw'])]:
    for nm in nms: show(d,nm)
# old classes containing SkeletonConfig
print('--- old fields type SkeletonConfig')
for i,t in old.items():
    for f in t['fields']:
        if 'SkeletonConfig' in f['type'] or 'SkeletonConfig'==t['name']:
            if 'SkeletonConfig' in f['type']: print(t['name'],hex(f['off']),f['type'],f['name']); break
print('--- new fields type vwf')
for i,t in new.items():
    for f in t['fields']:
        if f['type']=='vwf': print(t['name'],hex(f['off']),f['type'],f['name']); break
# old type of VehicleTransformModel fields names by class