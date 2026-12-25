import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
names=sys.argv[1:]
for nm in names:
    print('========',nm)
    for tbl,lbl in ((old,'OLD'),(new,'NEW')):
        for i,t in tbl.items():
            if t['name']==nm or t['name'].split('.')[-1]==nm:
                print(f" {lbl} #{i} name={t['name']} kind={t['kind']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
                for k,f in enumerate(t['fields'][:12]): print(f"    f{k} +0x{f['off']:x} {f['type']} {f['name']}")
                print('    ifaces',t['ifaces'][:6])
