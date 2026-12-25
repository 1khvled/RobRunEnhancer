import pickle
old,new=pickle.load(open(r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools\types2.pkl','rb'))
def show(tbl,lo,hi):
    for i in range(lo,hi):
        if i in tbl:
            t=tbl[i]
            print(f"{i:5d} {t['kind']:9s} f{len(t['fields']):2d} m{len(t['methods']):2d} p{len(t['props']):2d} base={t['base'][:32]:32s} name={t['name'][:36]} ifaces={t['ifaces'][:4]}")
print('=== old 3640-3660'); show(old,3640,3660)
print('=== new 3640-3660'); show(new,3640,3660)
print('=== old BattleModel fields 12-22')
ot=old[5556]
for k in range(12,22): f=ot['fields'][k]; print(k,hex(f['off']),f['type'],f['name'])
print('=== new fzg fields 12-22')
nt=new[6568]
for k in range(12,22): f=nt['fields'][k]; print(k,hex(f['off']),f['type'],f['name'])
print('=== new fzy base/ifaces', new[6552]['base'], new[6552]['ifaces'])
print('=== old 5538-5547'); show(old,5538,5547)
print('=== new 6690-6695'); show(new,6690,6695)
print('=== new 6560-6570'); show(new,6560,6570)
