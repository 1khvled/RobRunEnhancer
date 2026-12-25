import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for tag,p in [('OLD',root+r'\vendor\robrun-external-reader\dump\dump.cs'),('NEW',root+r'\dump_new\dump.cs')]:
    lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
    for i,l in enumerate(lines):
        if 'struct Dictionary<' in l and 'Namespace: ReadOnly' in '\n'.join(lines[max(0,i-3):i]):
            print(tag,i+1,l)
            print('\n'.join(lines[i:i+25])); break
    # find ReadOnly prefix near struct
    for i,l in enumerate(lines):
        if re.match(r'^public (readonly )?struct Dictionary<', l):
            print(tag,'cand',i+1, lines[i-2].strip(), '|', l[:100]); break