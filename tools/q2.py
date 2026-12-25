import pickle, collections
old,new=pickle.load(open(r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools\types2.pkl','rb'))
def show(tbl,lo,hi):
    for i in range(lo,hi):
        if i in tbl:
            t=tbl[i]
            print(f"{i:5d} {t['kind']:9s} f{len(t['fields']):2d} m{len(t['methods']):2d} p{len(t['props']):2d} base={t['base'][:34]:34s} name={t['name'][:50]}")
print('=== old 32110-32155'); show(old,32110,32155)
print('=== new with base containing aan< / art< / aro< / acm< / acw<')
for i,t in sorted(new.items()):
    b=t['base']
    if any(x in b for x in ('aan<','art<','aro<','acm<','acw<','ard<','arj<')):
        print(f"{i:5d} {t['kind']:9s} f{len(t['fields']):2d} m{len(t['methods']):2d} p{len(t['props']):2d} base={b[:36]:36s} name={t['name'][:40]}")
print('=== old subclasses PrimitiveData<>')
for i,t in sorted(old.items()):
    if 'PrimitiveData<' in t['base'] or 'PrimitiveModel<' in t['base'] or 'ReferenceData<' in t['base']:
        print(f"{i:5d} {t['kind']:9s} f{len(t['fields']):2d} m{len(t['methods']):2d} p{len(t['props']):2d} base={t['base'][:40]:40s} name={t['name'][:40]}")
