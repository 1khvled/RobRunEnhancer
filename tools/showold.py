import sys,re
p=r'C:\Users\Abdelli\Projects\RobRunEnhancer\vendor\robrun-external-reader\dump\dump.cs'
lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
name=sys.argv[1]
for i,l in enumerate(lines):
    if re.search(r'\b(class|struct|interface|enum)\s+'+re.escape(name)+r'\b', l):
        print('LINE',i+1)
        for x in lines[i:i+int(sys.argv[2] if len(sys.argv)>2 else 120)]:
            print(x)
            if x.strip()=='}': break
