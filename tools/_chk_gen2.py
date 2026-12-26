import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, mid = pickle.load(open(root + r'\tools\types2.pkl','rb'))
new = pickle.load(open(root + r'\tools\types_new.pkl','rb'))
def show(T,pref):
    for i,t in T.items():
        if t['name'].split('<')[0]==pref:
            print('  ', 'OLD' if T is old else ('MID' if T is mid else 'NEW'),i,t['name'],'kind',t.get('kind'),'base',t.get('base'),'nf',len(t['fields']),'nm',len(t['methods']),'np',len(t.get('props',[])),'ifaces',t.get('ifaces'))
            print('     fields:',[(hex(f['off']),f['type']) for f in t['fields']],'props:',[(p.get('name'),p.get('type')) for p in t.get('props',[])][:6],'methods:',[m.get('name') if isinstance(m,dict) else m for m in t.get('methods',[])][:8])
for p in ['NullablePrimitiveData','IPrimitiveData','IPrimitiveModel']: print('OLD',p); show(old,p)
for p in ['art','ard','nfc','aro']: print('MID',p); show(mid,p)
for p in ['jjn','jjp','jmg','jjh','yzp','yzw','jfc','jff','jft','jmi']: print('NEW',p); show(new,p)
