import sys
p=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\RobRunExternal\src\overlay\rr_game.c'
if len(sys.argv)>1 and sys.argv[1].endswith('.c'): p=sys.argv.pop(1)
lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
for spec in sys.argv[1:]:
    a,b=map(int,spec.split('-'))
    print(f'===== {a}-{b} =====')
    for i in range(a-1,min(b,len(lines))): print(f'{i+1:5}: {lines[i]}')
