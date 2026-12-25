import pickle,sys
old,new=pickle.load(open(r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools\types2.pkl','rb'))
def find(tbl,prefix):
    bt=chr(96)
    return [(i,t) for i,t in tbl.items() if t['name']==prefix or t['name'].startswith(prefix+'<') or t['name'].startswith(prefix+bt)]
which=sys.argv[1]
tbl=old if which=='old' else new
for base in sys.argv[2:]:
    rs=find(tbl,base)
    print('===',base,len(rs))
    for i,t in rs[:10]:
        print(i,t['name'],t['kind'],'base=',t['base'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'ifaces=',t['ifaces'][:4])
        for f in t['fields'][:8]: print('    +0x%x %s %s'%(f['off'],f['type'],f['name']))
        for m in t['methods'][:8]: print('    m',m['ret'],m['name'],m['params'])
