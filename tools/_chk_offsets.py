import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,filt=None,maxn=200):
    t=find(d,nm)
    if not t: print('MISSING',nm); return
    print('==',nm,t['name'],'base=',t['base'],'nf=',len(t['fields']))
    for k,f in enumerate(t['fields']):
        if filt and not filt(k,f): continue
        print('  %3d %-6s %-46s %s' % (k,hex(f['off']),f['type'][:46],f['name']))
show(new,'sqq',lambda k,f: f['off']>=0x130 or f['off'] in (0x58,0x70))
for nm in ['nvy','nwq','arc','arw','arj<e,','ahd']:
    for i,t in new.items():
        if t['name'].split('.')[-1]==nm or (nm=='arj<e,' and t['name'].split('.')[-1].startswith('arj<')):
            print('==',t['name'],'base=',t['base'],'nf=',len(t['fields']),'fields=',[(k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])])
            break
types=['pzt','fzy','fir','orq','nbc','sfg','lgg','fwu','fzc','ood','sfk','iri','fir','xpe']
t=find(new,'fzg')
for f in t['fields']:
    ts=f['type'].split('.')[-1]
    if ts in types or f['off'] in (0x38,0x180,0x198,0x248,0x358,0x470,0x4a0,0x4d0,0x518,0x540,0x630,0x650):
        print('fzg',hex(f['off']),f['type'],f['name'])
t=find(old,'BattleCharacterModel')
for f in t['fields']:
    if f['off'] in (0x38,0x40,0x58,0x60,0x70,0x150,0x160,0x1f0,0x258,0x138,0x1c8,0x1e0): print('OLD sqq',hex(f['off']),f['type'],f['name'])