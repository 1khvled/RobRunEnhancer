import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(nm,lim=30):
    t=find(new,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t['base'],'kind=',t.get('kind'),'nf=',len(t['fields']))
    for k,f in enumerate(t['fields'][:lim]): print('  %2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))
for nm in ['nwq','nvy','nef','ney','sef','sya','nbc','nrq','sfk','ncx','xof','nio','xpe','sfh','xpz','arw','arc','nfc<e>','nfa<e>','ard<e>','aae<e>','arj<e>','vzd','ncc']:
    show(nm, 22)