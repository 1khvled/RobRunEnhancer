import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,lim=20):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t['base'],'nf=',len(t['fields'])); [print('  ',k,hex(f['off']),f['type'][:44],f['name']) for k,f in enumerate(t['fields'][:lim])]
show(old,'CarEntityView',16); show(new,'dfc',16); show(old,'HelicopterEntityView',16); show(new,'trh',16)
show(old,'LootObjectModel',8); show(new,'nwi',8)
show(old,'BattleCharacterEntityView',8); show(new,'wyf',8)
show(old,'VehicleSeatsModel'); show(old,'VehicleSeatData'); show(new,'xof')
show(old,'ContainerModel',8); show(new,'sip',8)
show(old,'DoorModel',8); show(new,'nhc',8)
show(old,'HideObjectModel',6); show(new,'ncc',6)
show(old,'LocationHideObjectDescription',12); show(new,'vzd',12)
show(old,'CarModel',20); show(new,'ssf',20)
show(old,'HelicopterModel',20); show(new,'nrv',20)