import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
checks=[('pkl',0x28,'yiu'),('yiu',0xB8,'yim'),('yim',0xA0,'fzg'),('fzg',0x180,'fzy'),('fzg',0x198,'fir'),('fzg',0x358,'orq'),('fzg',0x4A0,'pzt'),('fzg',0x4D0,'sfg'),('fzg',0x518,'lgg'),('fzg',0x540,'nbc'),('fzg',0x650,'fwu'),('fzy',0x20,'lgg'),('fzy',0x50,'?'),('fzy',0x88,'ppi'),('fzy',0xA8,'nbg'),('sqq',0x38,'int'),('sqq',0x40,'xxr'),('sqq',0x58,'?'),('sqq',0x138,'?'),('sqq',0x150,'nef'),('sqq',0x160,'sef'),('sqq',0x1D0,'ncx'),('sqq',0x1E8,'sfk'),('sqq',0x1F8,'sya'),('sqq',0x260,'nbc'),('xxr',0x20,'xxc'),('xxr',0x28,'xxh'),('xxr',0x30,'xxg')]
for cls,off,typ in checks:
    t=find(new,cls)
    if not t: print(cls,'MISS'); continue
    hit=[(hex(f['off']),f['type'],f['name']) for f in t['fields'] if f['off']==off]
    print(cls,hex(off),'->',hit if hit else 'NOFIELD')
# lgg offsets
t=find(new,'lgg')
for off in [0x18,0x20,0x38,0x40,0x48,0x60,0x68,0xA0,0xB0,0x1B0]:
    hit=[(hex(f['off']),f['type'],f['name']) for f in t['fields'] if f['off']==off]
    print('lgg',hex(off),hit)
# sfk, svj, svb
for nm in ['sfk','ncc','vzd','nwy','nim','sip','nhc','nhb','nkd','nqz','nin','wyf','dfc','trh','ssf','nrv']:
    t=find(new,nm)
    if t: print(nm,[(hex(f['off']),f['type'][:38],f['name']) for f in t['fields'][:12]])