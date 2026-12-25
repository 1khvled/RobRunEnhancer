import pickle,re,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for nm in ['PhysicsLinkedListData','PhysicsLinkedListLinksData','PhysicsShapeLinkedListData','PhysicsSceneModel','PhysicsData','PhysicsShapesData','PhysicsStaticShapesData','PhysicsRegularGridData','BVHTreeData','PhysicsShapesData']:
    hits=[(i,t['name'],t['kind'],len(t['fields']),t['base']) for i,t in new.items() if t['name'].split('.')[-1]==nm or t['name']==nm]
    print('OLDNAME',nm,'->',[(h[0],h[1],h[2],h[3]) for h in hits][:6])
print('--- new classes whose fields mention Physics-like names or base matches')
# print classes by old base chain? just list names containing Physics substring
print([ (i,t['name']) for i,t in new.items() if 'Physics' in t['name']][:30])
print('--- dump scan')
want=['aro<','art<','aae<','aac','aab','acw<','ack<','acd ']
lines=open(root+r'\dump_new\dump.cs',encoding='utf-8',errors='replace').read().splitlines()
for w in want:
    for i,l in enumerate(lines):
        if l.startswith('public ') and ('class '+w in l or 'struct '+w in l):
            print('=====',l.strip(),'@',i+1)
            for j in range(i+1,min(i+45,len(lines))):
                s=lines[j].strip()
                if s.startswith('// Properties') or s.startswith('// Methods'): break
                if '// 0x' in s or s.startswith('public class') or s.startswith('public abstract') or s.startswith('public interface'): print('   ',s)
            break