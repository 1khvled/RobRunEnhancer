import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
i,t=find(new,'yiu')
print('NEW yiu fields:'); [print('  %2d %-6s %-44s %s' % (k,hex(f['off']),f['type'][:44],f['name'])) for k,f in enumerate(t['fields'])]
print('yim refs:',[(hex(f['off']),f['type'],f['name']) for f in t['fields'] if f['type'].split('.')[-1]=='yim'])
i,t=find(old,'Game')
print('OLD Game fields:'); [print('  %2d %-6s %-44s %s' % (k,hex(f['off']),f['type'][:44],f['name'])) for k,f in enumerate(t['fields'])]
# old ood map vs new: map old ood fields order to new ood fields
print('--- old ood all:'); i,t=find(old,'BattleAimTargetUpdater'); [print('  ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('--- old fzc all:'); i,t=find(old,'BattleEntitiesUpdater'); [print('  ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'][:12])]
print('--- new fzc all:'); i,t=find(new,'fzc'); [print('  ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'][:16])]
print('--- old fzy all:'); i,t=find(old,'BattleEntitiesModel'); [print('  ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('--- new fzy all:'); i,t=find(new,'fzy'); [print('  ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]