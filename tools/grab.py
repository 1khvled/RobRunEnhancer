import re, io, sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
def grab(path, startpat, n=80):
    out=[]; on=False
    with open(path,'r',encoding='utf-8',errors='replace') as f:
        for line in f:
            if not on:
                if startpat in line:
                    on=True; out.append(line.rstrip())
            else:
                out.append(line.rstrip())
                if len(out)>=n: break
    return out
for line in grab(root+r'\dump_new\dump.cs','public class fzg // TypeDefIndex: 6568', 80): print(line[:220])
print('--- old BattleModel first 80 ---')
for line in grab(root+r'\vendor\robrun-external-reader\dump\dump.cs','public class BattleModel // TypeDefIndex: 5556', 80): print(line[:220])
