import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
for path,cls,pats in [
 (root+r'\vendor\robrun-external-reader\dump\dump.cs','public class BattleModel', [r'0x4A0',r'0x540',r'0x630',r'0x650',r'0x38',r'0x90',r'0x358']),
 (root+r'\dump_new\dump.cs','public class fzg', [r'0x4A0',r'0x540',r'0x630',r'0x650',r'0x38',r'0x90',r'0x358'])]:
    print('====',cls)
    with open(path,'r',encoding='utf-8',errors='replace') as f:
        start=None
        for idx,line in enumerate(f,1):
            if line.startswith(cls+' '):
                start=idx; print('line',idx,line.strip()[:120]); break
        found=0
        for idx,line in enumerate(f,1):
            if idx<start: continue
            if idx>start+900: break
            if '// Fields' in line: pass
            if re.search(r'// (0x4A0|0x540|0x630|0x650|0x38|0x90|0x358)\b',line,re.I) or ('public ' in line and '{ get;' in line and found<6):
                print(idx,line.rstrip()[:160]); found+=1
