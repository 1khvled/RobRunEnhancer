import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for tag,p in [('OLD',root+r'\vendor\robrun-external-reader\dump\dump.cs'),('NEW',root+r'\dump_new\dump.cs')]:
    print('==============',tag)
    lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
    for i,l in enumerate(lines):
        if re.search(r'class <>c__DisplayClass(5_0|46_0|3_0)\b', l):
            print(i+1, l.strip())
            for j in range(i+1, min(i+22, len(lines))):
                s=lines[j].strip()
                if s.startswith('//') or s.startswith('public') and 'k__BackingField' in s or s.startswith('private') or s.startswith('public ') and '//' in s and '0x' in s: print('   ',s)
                if s.startswith('// Properties') or s.startswith('// Methods'): break