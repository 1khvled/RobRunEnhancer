import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl', 'rb'))
def show(tbl,i):
    t=tbl.get(i)
    if not t: print('MISSING',i); return
    print('#'+str(i), repr(t['name']), t['kind'], 'ns='+t['ns'], 'f%d m%d p%d'%(len(t['fields']),len(t['methods']),len(t['props'])), 'base='+t['base'])
    for k,f in enumerate(t['fields']): print('   f%d +0x%x %s %s'%(k,f['off'],f['type'][:60],f['name']))
print('=== NEW 13220-13250')
for i in range(13220,13251): show(new,i)
print('=== search new VoiceChatRoomModel-like')
for i,t in new.items():
    if len(t['fields'])==7 and t['fields'][0]['off']==0x10 and t['fields'][0]['type']=='string' and t['fields'][1]['type']=='bool' and 12000<i<15000:
        show(new,i)
print('=== search new ParticipantModel-like')
for i,t in new.items():
    if len(t['fields'])==6 and t['fields'][0]['off']==0x10 and 'ProductUserId' in t['fields'][0]['type']:
        show(new,i)
