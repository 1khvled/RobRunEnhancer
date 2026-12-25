import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for onm,nid,tag in [('BattleCharacterEntityView',11468,'wyf'),('CarEntityView',10156,'dfc'),('HelicopterEntityView',11145,'trh')]:
    oid=[i for i,t in old.items() if t['name'].split('.')[-1]==onm][0]
    print('===',onm,'->',tag,oid,nid)
    print(' OLD:'); [print('  o%2d %-6s %-44s %s' % (k,hex(f['off']),f['type'][:44],f['name'])) for k,f in enumerate(old[oid]['fields'][:12])]
    print(' NEW:'); [print('  n%2d %-6s %-44s %s' % (k,hex(f['off']),f['type'][:44],f['name'])) for k,f in enumerate(new[nid]['fields'][:12])]
    # field at old 0x28 type
    tf=[f['type'] for f in old[oid]['fields'] if f['off'] in (0x28,0x30)]
    print('  old types @0x28/0x30:',tf)