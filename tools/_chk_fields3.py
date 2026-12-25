import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['nef','lpd','vee','xxc','xxg','sef','sya','nbc','ncx','sfk','svj','ncc','vzd','fir','nec','nfa<e>','nfc<e>','ard<e>','aae<e>','arw','arc']:
    t=find(new,nm)
    if not t: print('NEW',nm,'MISS'); continue
    print('NEW',nm,'base=',t.get('base'),'kind=',t.get('kind'),'nf=',len(t['fields']))
    for f in t['fields'][:14]: print('   ',hex(f['off']),f['type'][:56],f['name'])