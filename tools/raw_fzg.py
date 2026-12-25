import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
path=root+r'\dump_new\dump.cs'
# read lines around fzg using file scan? whole file ~ maybe 150MB; use mmap? read via binary iter
start=None
with open(path,'r',encoding='utf-8',errors='replace') as f:
    for idx,line in enumerate(f,1):
        if line.startswith('public class fzg // TypeDefIndex: 6568'):
            start=idx; break
    print('start',start)
    # need reopen
with open(path,'r',encoding='utf-8',errors='replace') as f:
    for idx,line in enumerate(f,1):
        if idx>=start and idx<start+1300:
            if re.search(r'// 0x4[aAbB]|// 0x54|// 0x630|// 0x38',line) or ('// 0x' not in line and ('s' in line and 'get_' in line)):
                print(idx, line.rstrip()[:160])
        if idx>=start+1300: break
