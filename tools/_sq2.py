import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def show(d, idx, lo, hi):
    for k,f in enumerate(d[idx]['fields']):
        if lo<=f['off']<=hi: print('   %-6s %-46s %s' % (hex(f['off']),f['type'][:46],f['name']))
print('OLD sqq 0x130-0x170'); show(old,4336,0x130,0x170)
print('NEW sqq 0x130-0x170'); show(new,4337,0x130,0x170)
print('OLD sqq 0x1c0-0x210'); show(old,4336,0x1c0,0x210)
print('NEW sqq 0x1c0-0x210'); show(new,4337,0x1c0,0x210)
for nm in ['WeaponModel','IWeaponModel','nef','nex','ney','sqp','sqn']:
    for d,tag in [(old,'OLD'),(new,'NEW')]:
        for i,t in d.items():
            if t['name'].split('.')[-1]==nm and t['kind'] in ('class','struct','interface'):
                print(tag,nm,i,t['name'],t['kind'],'base=',t['base'],'f=',[(hex(f['off']),f['type'][:30],f['name']) for f in t['fields'][:6]])