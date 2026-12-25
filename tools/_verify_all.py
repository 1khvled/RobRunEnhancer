import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
def p(nm):
    i,t=find(new,nm)
    if not t: print('NEW',nm,'MISSING'); return
    print('NEW',nm,i,t['name'],t['kind'],'base=',t['base'],'nf=',len(t['fields']))
    for k,f in enumerate(t['fields']): print('   n%2d %-6s %-44s %s' % (k,hex(f['off']),f['type'][:44],f['name']))
for nm in ['yiu','yim','pkl','sfk','svj','ncx','nbc','sya','sef','nef','xxr','xxc','xxh','xxg','nrq','nvf','nvp','svx','nbg','sqq','fzg','fzy','fzc','fir','ood','orq','ssf','nrv','lgg','sip','nhc','nhb','nwy','nim','ncc','vzd','xpz','xpe','sfh','sfg','pzt','wyf','dfc','trh','nio','xof','lpd','acd']:
    p(nm)