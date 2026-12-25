import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(tbl,name):
    r=[(i,t) for i,t in tbl.items() if t['name']==name or t['name'].split('.')[-1]==name]
    return r
def side(oldname,newname=None):
    os=find(old,oldname)
    if not os: print('OLD NOT FOUND',oldname); return
    oi,ot=os[0]
    ns=find(new,newname or '') if newname else []
    if not ns:
        # search by index guess +-10
        cand=[(i,new[i]) for i in range(oi-15,oi+16) if i in new]
        print('NEW not found by name; nearby:',[(i,t['name'],len(t['fields'])) for i,t in cand])
        return
    ni,nt=ns[0]
    print(f"### OLD #{oi} {ot['name']} f{len(ot['fields'])} m{len(ot['methods'])} p{len(ot['props'])} base={ot['base']}  <-> NEW #{ni} {nt['name']} f{len(nt['fields'])} m{len(nt['methods'])} p{len(nt['props'])} base={nt['base']}")
    n=max(len(ot['fields']),len(nt['fields']))
    for k in range(n):
        of=ot['fields'][k] if k<len(ot['fields']) else None
        nf=nt['fields'][k] if k<len(nt['fields']) else None
        s=''
        if of: s+=f"f{k:3d} +0x{of['off']:<3x} {of['type'][:30]:30s} {of['name'][:34]:34s}"
        else: s+=' '*74
        s+=' | '
        if nf: s+=f"f{k:3d} +0x{nf['off']:<3x} {nf['type'][:28]:28s} {nf['name'][:34]:34s}"
        print(s)
for arg in sys.argv[1:]:
    if '=' in arg:
        a,b=arg.split('=',1)
    else: a=b=arg
    side(a,b)
