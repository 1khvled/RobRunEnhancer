import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for tag,p in [('OLD',root+r'\vendor\robrun-external-reader\dump\dump.cs'),('NEW',root+r'\dump_new\dump.cs')]:
    t=open(p,encoding='utf-8',errors='replace').read()
    print(tag,'DisplayClass lines:', len(re.findall(r'DisplayClass', t)))
    for m in re.finditer(r'^(?:public|internal|private).*?(class|struct)\s+([^\s:]+).*?(DisplayClass[^\s:]*)', t, re.M):
        pass
    # just show first 15 unique names containing DisplayClass
    names=set(re.findall(r'([<>A-Za-z0-9_`]+DisplayClass[<>A-Za-z0-9_`]*)', t))
    print(tag, sorted(names)[:30])
    print(tag,'lines with literal <>c__DisplayClass5_0:', t.count('<>c__DisplayClass5_0'), ' 46_0:', t.count('<>c__DisplayClass46_0'), ' 3_0:', t.count('<>c__DisplayClass3_0'))
    print(tag,'<>c__ names sample:', sorted(set(re.findall(r'(<>c__?[A-Za-z0-9_`<>]*)', t)))[:20])