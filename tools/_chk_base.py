import pickle
root=r'C:\\Users\\Abdelli\\Projects\\RobRunEnhancer'
old,new=pickle.load(open(root+r'\\tools\\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def chain(d,nm,depth=6):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    cur=t
    for _ in range(depth):
        print('  ',cur['name'],'kind=',cur.get('kind'),'fields=',[(hex(f['off']),f['type'],f['name']) for f in cur['fields'][:8]])
        b=cur.get('base')
        if not b: break
        bname=b.split('.')[-1]
        nxt=find(d,bname)
        if not nxt:
            # try exact name match
            nxt=None
            for i,x in d.items():
                if x['name']==b or x['name'].split('.')[-1]==bname: nxt=x; break
            if not nxt: print('   base missing:',b); break
        cur=nxt
print('OLD vee chain'); chain(old,'InventoryItemDescription')
print('NEW vee chain'); chain(new,'vee')
print('NEW fk chain'); chain(new,'fk')
print('OLD EnumItem chain'); chain(old,'EnumItem')
print('NEW acd chain'); chain(new,'acd')
print('NEW zly chain'); chain(new,'zly')
print('NEW iy'); chain(new,'iy',3)