import re, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
p=root+r'\vendor\robrun-external-reader\dump\dump.cs'
cur=''
hits=collections.Counter(); samples={}
with open(p,encoding='utf-8',errors='replace') as f:
    for line in f:
        if line.startswith('public ') or line.startswith('internal ') or line.startswith('private '):
            m=re.match(r'(?:public|internal|private)\s+(?:sealed\s+|abstract\s+|static\s+)?(?:class|struct|interface|enum)\s+([\w.`<>]+)', line)
            if m: cur=m.group(1)
        if 'BattleCameraModel' in line and cur!='BattleCameraModel':
            s=line.strip()[:180]
            hits[cur]+=1
            samples.setdefault(cur, s)
print('classes referencing BattleCameraModel:', len(hits))
for c,n in hits.most_common(60): print('%4d %-55s %s' % (n, c, samples[c][:110]))