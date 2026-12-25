import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
which='new'
args=[a for a in sys.argv[1:]]
if args and args[0] in ('old','new'): which=args.pop(0)
tbl=old if which=='old' else new
def find(tbl,name):
    r=[(i,t) for i,t in tbl.items() if t['name']==name or t['name'].split('.')[-1]==name]
    return r
maxf=60; maxm=12; showm=1
for a in args:
    if a.startswith('--maxf='): maxf=int(a.split('=')[1]); continue
    if a.startswith('--maxm='): maxm=int(a.split('=')[1]); continue
    if a=='--nom': showm=0; continue
    res=[]
    for x in a.split(','):
        if x.isdigit(): 
            if int(x) in tbl: res.append((int(x),tbl[int(x)]))
        else: res += find(tbl,x)
    for i,t in res:
        print(f"=== {which} #{i} {t['name']} kind={t['kind']} base={t['base']} ns={t.get('ns','')} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} ifaces={t.get('ifaces',[])}")
        for k,f in enumerate(t['fields'][:maxf]): print(f"  f{k:3d} +0x{f['off']:x} {f['type']} {f['name']}")
        if len(t['fields'])>maxf: print('   ...',len(t['fields']))
        if showm:
            for k,m in enumerate(t['methods'][:maxm]): print(f"  m{k} {m['ret']} {m['name']}({', '.join(m['params'])})")
            if len(t['methods'])>maxm: print('   ...methods',len(t['methods']))
