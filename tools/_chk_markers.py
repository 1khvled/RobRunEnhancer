import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,n=12):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields'][:n]: print('  ',hex(f['off']),f['type'][:55],f['name'])
for d,lbl,pairs in [
(old,'OLD',[('DoorModel',12),('DoorStateModel',8),('DoorStateDescription',8),('ContainerModel',10),('LootModel',10),('VehicleLootModel',10),('PositionModel',6),('InteractPositionModel',6)]),
(new,'NEW',[('nhc',12),('nhb',8),('vno',8),('sip',10),('nwy',10),('nim',10),('nqz',6),('nkd',6)]),
]:
    for nm,n in pairs: show(d,nm,n)
t=find(new,'fzy'); print('fzy refs at 0x30,0x70,0x80,0x90,0x98,0xb0,0xb8,0xc0,0xc8,0xd0:',[(hex(f['off']),f['type'],f['name']) for f in t['fields'] if f['off'] in (0x30,0x70,0x80,0x90,0x98,0xb0,0xb8,0xc0,0xc8,0xd0)])
print('--- old BattleModel offsets at 0x248 etc')
# check new sfg, ppi types
show(new,'ppi',12); show(new,'sfg',6)
# iy names
for i,t in new.items():
    nm=t['name'].split('.')[-1]
    if nm.startswith('iy'): print('IY',i,t['name'],'base=',t.get('base'),'fields=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:5]])
# old closures display class 5
for i,t in old.items():
    nm=t['name'].split('.')[-1]
    if nm.startswith('<>c__DisplayClass5_0') and len(t.get('fields',[]))<=4 and any(f['type']=='IReadOnlyList' or 'List' in f['type'] for f in t['fields']):
        pass