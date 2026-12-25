import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for i in [9161,9162,9170,9175,9180,9200,9250,9260]:
    t=old.get(i)
    if t: print('OLD',i,t['name'],t['kind']); [print('   %-6s %-38s %s' % (hex(f['off']),f['type'][:38],f['name'])) for f in t['fields'][:8]]
print('--- search old CharacterHeadManualControlView / CharacterTorsoDeformationView')
for d,tag in [(old,'OLD'),(new,'NEW')]:
    for i,t in d.items():
        if t['name'].split('.')[-1] in ('CharacterHeadManualControlView','CharacterTorsoDeformationView','wby','wqz'):
            print(tag,i,t['name'],t['kind'],'base',t['base'])
            for k,f in enumerate(t['fields'][:10]): print('   %s %-6s %-38s %s' % (('o' if tag=='OLD' else 'n')+str(k),hex(f['off']),f['type'][:38],f['name']))