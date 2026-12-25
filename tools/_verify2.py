import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
def dump(d,tag,nm,typ=None):
    i,t=find(d,nm)
    print(tag,nm,i,'base=',t['base'],'nf=',len(t['fields']))
    for k,f in enumerate(t['fields']):
        if typ is None or f['type'].split('.')[-1] in typ or f['off'] in (0x10,0x28,0x38,0x48,0x70,0x78,0xa8,0xc0,0xe0,0xe8,0x180,0x198,0x248,0x358,0x4a0,0x4d0,0x518,0x540,0x650):
            print('   %2d %-6s %-46s %s' % (k,hex(f['off']),f['type'][:46],f['name']))
dump(old,'OLD','UnityEntry'); dump(old,'OLD','Game'); dump(old,'OLD','GameModel')
print('--- NEW yiu fields at 0xc8..0xd8:'); i,t=find(new,'yiu'); [print('   ',hex(f['off']),f['type'],f['name']) for f in t['fields'] if 0xc0<=f['off']<=0xe0]
print('--- NEW yim all:'); i,t=find(new,'yim'); [print('   ',hex(f['off']),f['type'][:40],f['name']) for f in t['fields']]
print('--- OLD GameModel all:'); i,t=find(old,'GameModel'); [print('   ',hex(f['off']),f['type'][:40],f['name']) for f in t['fields'][:8]]
print('--- search fzg refs in new classes around yiu/yim:')
for nm in ['yiu','yim']:
    i,t=find(new,nm); print(nm,[ (hex(f['off']),f['type'],f['name']) for f in t['fields'] if 'fzg' in f['type']])
print('--- OLD ood vs NEW ood:'); dump(old,'OLD','BattleAimTargetUpdater'); dump(new,'NEW','ood')
print('--- OLD fzg vs NEW fzg key:'); dump(old,'OLD','BattleModel'); dump(new,'NEW','fzg')
print('--- OLD fzy vs NEW fzy:'); dump(old,'OLD','BattleEntitiesModel'); dump(new,'NEW','fzy')
print('--- OLD fzc vs NEW fzc:'); dump(old,'OLD','BattleEntitiesUpdater'); dump(new,'NEW','fzc')
print('--- OLD orq vs NEW orq:'); dump(old,'OLD','BattleCameraModel'); dump(new,'NEW','orq')
print('--- OLD sfg/xpe vs NEW:'); dump(old,'OLD','BattleCharacterSlotsModel'); dump(new,'NEW','sfg'); dump(old,'OLD','BattleCharacterSlotData'); dump(new,'NEW','xpe')