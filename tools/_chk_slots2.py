import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def chain(d,nm,depth=5):
    cur=find(d,nm); seen=0
    while cur and seen<depth:
        print('  ',cur['name'],'base=',cur['base'],'kind=',cur.get('kind'),'fields=',[(hex(f['off']),f['type'],f['name']) for f in cur['fields'][:12]])
        b=cur.get('base')
        if not b: break
        bn=b.split('.')[-1]
        nxt=find(d,bn)
        if not nxt:
            for x in d.values():
                if x['name']==b or x['name'].split('.')[-1]==bn: nxt=x; break
        cur=nxt; seen+=1
print('OLD ClientCharacterSlotsModel'); chain(old,'ClientCharacterSlotsModel')
print('OLD BattleCharacterSlotsModel'); chain(old,'BattleCharacterSlotsModel')
print('NEW ppi'); chain(new,'ppi')
print('NEW sfg'); chain(new,'sfg')
print('NEW sfh'); chain(new,'sfh')
print('OLD BattleCharacterSlotModel'); chain(old,'BattleCharacterSlotModel')
print('NEW irf'); chain(new,'irf')
print('OLD BattleCharacterSlotDescription'); chain(old,'BattleCharacterSlotDescription')
print('NEW xpe'); chain(new,'xpe')
print('OLD BattleCharacterSlotData'); chain(old,'BattleCharacterSlotData')