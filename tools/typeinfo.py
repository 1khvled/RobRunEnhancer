import pickle,sys,collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def detail(tbl,i,maxm=20):
    t=tbl.get(i)
    if not t: print('MISSING',i); return
    print(f"#{i} {t['name']} {t['kind']} ns={t['ns']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    for k,f in enumerate(t['fields']): print(f"  f{k} +0x{f['off']:x} {f['type']} {f['name']}")
    for k,p in enumerate(t['props']): print(f"  p{k} {p['type']} {p['name']}")
    for k,m in enumerate(t['methods'][:maxm]): print(f"  m{k} {m['ret']} {m['name']}({','.join(m['params'])})")
    if len(t['methods'])>maxm: print('  ...methods',len(t['methods']))
cmds=sys.argv[1:]
for c in cmds:
    if c=='subs':
        # next arg base name, scan new and old
        continue
    if ':' in c:
        which,ids=c.split(':')
        tbl=old if which=='o' else new
        for x in ids.split(','):
            if '-' in x:
                a,b=map(int,x.split('-')); rng=range(a,b+1)
            else: rng=[int(x)]
            for i in rng: detail(tbl,i)
    elif c.startswith('subnew='):
        base=c.split('=',1)[1]
        print('== NEW subclasses base',base)
        # match short base name (strip namespace)
        for i,t in sorted(new.items()):
            if t['base'].split('.')[-1]==base or t['base']==base:
                print(f"  #{i} {t['name']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    elif c.startswith('subold='):
        base=c.split('=',1)[1]
        print('== OLD subclasses base',base)
        for i,t in sorted(old.items()):
            if t['base'].split('.')[-1]==base or t['base']==base:
                print(f"  #{i} {t['name']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    elif c.startswith('baseof='):
        nm=c.split('=',1)[1]
        for i,t in sorted(new.items()):
            if t['name']==nm: print('NEW',f"#{i} {t['name']} base={t['base']} ifaces={t['ifaces']}")
        for i,t in sorted(old.items()):
            if t['name']==nm: print('OLD',f"#{i} {t['name']} base={t['base']} ifaces={t['ifaces']}")
