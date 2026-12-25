import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
def section(path,prefix):
    out=[]; on=False
    with open(path,'r',encoding='utf-8',errors='replace') as f:
        for line in f:
            if not on:
                if line.startswith(prefix+' ') and '// TypeDefIndex' in line:
                    on=True; out.append(line.rstrip())
            else:
                if line.strip() and line[0] not in ' \t[]{}' and not line.startswith('//'):
                    break
                out.append(line.rstrip())
    return out
for path,prefix in [(root+r'\vendor\robrun-external-reader\dump\dump.cs','public class BattleModel'),(root+r'\dump_new\dump.cs','public class fzg')]:
    sec=section(path,prefix)
    print('====',prefix,'len',len(sec))
    for l in sec:
        if re.search(r'// (0x4A0|0x540|0x630|0x650|0x38|0x90|0x358)\b',l,re.I) or ('{ get;' in l and ('0x' not in l)):
            print(l[:150])
