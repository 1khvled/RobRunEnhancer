import re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
data=open(root+r'\dump_new\dump.cs',encoding='utf-8',errors='replace').read()
# find class declarations near 'orq'
for m in re.finditer(r'(public|internal).*?class (orq|oro)\b', data):
    s=m.start(); e=data.find('\n\n', s+1000)
    print('AT',s); print(data[s:s+3500]); print('-----')