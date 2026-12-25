import re,sys,pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
s=open(root+r'\dump_new\dump.cs',encoding='utf-8',errors='replace').read()
def cls(sig):
    # sig e.g. 'public class fzy '
    i=s.find(sig)
    if i<0:
        print('NOTFOUND',sig); return
    j=s.rfind('// Namespace:',0,i)
    k=s.find('// TypeDefIndex:',i)
    end=min([x for x in [s.find('\npublic ',i+10), s.find('\ninternal ',i+10), s.find('\n\tpublic ',i+10), s.find('\n}',i+10)] if x>0] or [i+4000])
    # better: find next top-level declaration line after TypeDefIndex
    m=re.search(r'\n(?=(?:public |internal |private |protected )?(?:sealed |abstract |static |unsafe )*(?:class|struct|enum|interface) )', s[k:])
    # simpler: print first 80 lines
    block=s[j:k+ min(12000, len(s)-k)]
    lines=block.splitlines()
    print('\n'.join(lines[:140]))
    print('...')
for sig in sys.argv[1:]:
    cls(sig)
