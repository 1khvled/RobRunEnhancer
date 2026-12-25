import pickle, sys, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def idxs(tbl,name):
    return [i for i,t in tbl.items() if t['name']==name]
def show(tbl,label,i,maxf=300):
    t=tbl[i]
    print(f"=== {label} #{i} {t['name']} {t['kind']} ns={t['ns']} base={t['base']} ifaces={t['ifaces'][:3]} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    for k,f in enumerate(t['fields'][:maxf]):
        print(f"  f[{k:3}] 0x{f['off']:x} {f['type'][:55]:55} {f['name']}")
    if maxf<len(t['fields']): print('  ... %d more'%(len(t['fields'])-maxf))
    for k,p in enumerate(t['props'][:40]):
        print(f"  p[{k:3}] {p['type'][:55]:55} {p['name']}")
    if len(t['props'])>40: print('  ... props %d'%len(t['props']))
    for k,m in enumerate(t['methods'][:25]):
        print(f"  m[{k:3}] {m['ret'][:35]:35} {m['name']}({', '.join(m['params'])[:80]})")
    if len(t['methods'])>25: print('  ... methods %d'%len(t['methods']))
if __name__=='__main__':
    which=sys.argv[1]
    for arg in sys.argv[2:]:
        tbl=old if which=='old' else new
        if arg.isdigit(): ids=[int(arg)]
        else:
            ids=[]
            for nm in arg.split(','):
                x=idxs(tbl,nm); print('NAME',nm,'ids',x); ids+=x
        for i in ids: show(tbl,which.upper(),i)
