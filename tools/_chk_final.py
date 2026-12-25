import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,maxf=30):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']),'kind=',t.get('kind'))
    for f in t['fields'][:maxf]: print('  ',hex(f['off']),f['type'][:62],f['name'])
for nm in ['sfh','xpe','sfg','ppi','nwx','nwv','zcn','zct','zcm','zcv','vee','lpd','fww','fwu','mas','ncc','vzd','svj','sfk','nkk']:
    show(new,nm)