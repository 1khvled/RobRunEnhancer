import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
for nm in ['arw','arc','ard','arp','akr','aro','art','aae','acw','ack','acm','nfa','nfc']:
    for d,tag in [(old,'OLD'),(new,'NEW')]:
        hits=[(i,t) for i,t in d.items() if t['name'].split('.')[-1]==nm or t['name']==nm or t['name'].split('.')[-1].startswith(nm+chr(96)) or t['name'].split('.')[-1].startswith(nm+'<')]
        for i,t in hits[:4]:
            print(tag,nm,i,t['name'],t['kind'],'base=',t['base'],'f=',[(hex(f['off']),f['type'][:30],f['name']) for f in t['fields'][:6]])
print('--- concrete aae/nfa instances new:')
for i,t in new.items():
    b=t['name'].split('.')[-1]
    if b.startswith('aae<') or b.startswith('art<') or b.startswith('nfa<') or b.startswith('nfc<') or b.startswith('arj<') or b.startswith('acw<'):
        if t['fields']: print(' ',i,t['name'],t['kind'],'base',t['base'],[(hex(f['off']),f['type'][:26],f['name']) for f in t['fields'][:6]])