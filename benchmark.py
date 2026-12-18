import random,sys,os,time,io,contextlib,csv,json,threading,statistics,subprocess,hashlib
from pathlib import Path
import psutil,solver
SEED=483015
base=Path('results');base.mkdir(exist_ok=True)
def offline(event,args):
    if event in ('socket.connect','socket.bind') and args[1][0]!='127.0.0.1':raise PermissionError('offline')
sys.addaudithook(offline)
def trusted(program):
    # Only called for source built from the fixed templates below. Never execute model output here.
    out=io.StringIO()
    with contextlib.redirect_stdout(out):exec(program,{})
    return out.getvalue()
def make(i):
    r=random.Random(SEED+i);pick=r.choice
    a=[r.randrange(-12,21) for _ in range(r.randrange(5,15))]
    p=f'a={a}\n'
    op=pick(['+','-','*','//','%','**','^','&','|'])
    n=r.randint(2,5)
    transform=pick(['abs(x)','x*x','x+1','x%5','-x','x^3','x//2','x**3','int(str(abs(x))[0])'])
    filt=pick(['x>0','x%2','x<3','x!=0','x%3!=1','True'])
    ag=pick(['sum','sorted','tuple','len','max','min','str'])
    if i<1500:
        level='Beginner'
        variants=[
        ('operators',f'print((a[0] {op} {n}) + a[1] * a[-1])'),
        ('truth',f'print(a[0] < a[1] <= a[2] or not (a[3] {op} {n}))'),
        ('branch','for x in a:\n if x < 0: print("neg")\n elif x==0: pass\n else: print('+transform+')'),
        ('while','i=0\nwhile i<len(a):\n x=a[i]\n i+=1\n if x==0: break\n if '+filt+': continue\n print('+transform+')'),
        ('slicing',f'print(tuple(a)[{r.randint(-6,4)}::{pick([-3,-2,1,2,3])}])'),
        ('strings',f's=":".join(map(str,a))\nprint(s[::-1].replace("{n}","X").split(":"))'),
        ('types','for x in [a,tuple(a),set(a),str(a),dict(enumerate(a)),bool(a),a[0]/2]: print(type(x).__name__,bool(x))'),
        ('functions','def f(x): return '+transform+'\nprint(f(a[0])+f(a[-1]))'),
        ('sets',f'print(sorted(set(a[:{n}])^{""}set(a[{n}:])))'),
        ('dicts','d={}\nfor x in a: d[x]='+transform+'\nprint(list(d.items()))'),
        ('float',f'print(round(sum(a)/len(a),{n}),0.1+0.2==0.3)'),
        ('short circuit','for x in a: print(x and 15//x or "zero")'),
        ('input','import io,sys\nsys.stdin=io.StringIO(str(a[0])+"\\n")\nprint(int(input())*2)')]
    elif i<3500:
        level='Intermediate'
        variants=[
        ('nested loops',f'print([[x*y for y in a[:{n}] if x!=y] for x in a if {filt}])'),
        ('comprehension',f'print({ag}([{transform} for x in a if {filt}] or [0]))'),
        ('lambda',f'print(sorted(a,key=lambda x:({transform},x),reverse={pick([True,False])}))'),
        ('search','import bisect\nb=sorted(a)\nprint([bisect.bisect_left(b,v) for v in a])'),
        ('recursion','def f(b):\n if not b:return 0\n x=b[0]\n return ('+transform+')-f(b[1:])\nprint(f(a))'),
        ('exceptions','for x in a:\n try:print(a[x]//x)\n except IndexError:print("index")\n except ArithmeticError:print("math")\n finally:print(x)'),
        ('scope','def f(x):\n def g():\n  nonlocal x\n  x+=1\n  return '+transform+'\n return g(),g()\nprint(list(map(f,a)))'),
        ('aliasing','import copy\nb=[a]*3\nc=copy.deepcopy(b)\nd=copy.copy(b)\nb[1].append(7)\nprint(c,d,b[0] is b[1])'),
        ('inheritance','class A:\n def f(self,x):return '+transform+'\nclass B(A):\n def f(self,x):return super().f(x)+1\nprint([obj.f(x) for obj in [A(),B()] for x in a])'),
        ('regex','import re\nprint(re.findall(r"-?\\d+",str(a)))'),
        ('math','import math\nprint([math.gcd(x,sum(a)) for x in a])'),
        ('file streams','import io\nf=io.StringIO()\nfor x in a:print(x,file=f)\nf.seek(0)\nprint(sum(map(int,f)))'),
        ('mutable defaults','def f(x,z=[]):z.append('+transform+');return sum(z)\nprint(list(map(f,a)))')]
    elif i<5500:
        level='Advanced'
        variants=[
        ('MRO','class A:\n def f(self,x):return '+transform+'\nclass B(A):\n def f(self,x):return super().f(x)+2\nclass C(A):\n def f(self,x):return 3*super().f(x)\nclass D('+pick(['B,C','C,B'])+'):pass\nprint(list(map(D().f,a)))'),
        ('decorators','def d(f):return lambda x:f(x)+f(-x)\n@d\ndef f(x):return '+transform+'\nprint(list(map(f,a)))'),
        ('generators','g=('+transform+' for x in a if '+filt+')\nprint(next(g,None),list(g),list(g))'),
        ('late binding','b=[lambda:x for x in a]\nc=[lambda x=x:'+transform+' for x in a]\nprint([f() for f in b+c])'),
        ('context manager','class M:\n def __enter__(self):return a[0]\n def __exit__(self,t,v,b):print(t.__name__);return True\nwith M() as x:raise ValueError(x)\nprint(sum(a))'),
        ('metaclass','class Meta(type):\n def __new__(m,n,b,d):d["val"]=sum(a);return super().__new__(m,n,b,d)\nclass A(metaclass=Meta):pass\nprint(A.val)'),
        ('descriptor','class D:\n def __get__(self,o,t):return o.x*2\nclass C:v=D()\nc=C()\nfor x in a:c.x=x;print(c.v)'),
        ('abstract class','from abc import ABC,abstractmethod\nclass Base(ABC):\n @abstractmethod\n def f(self,x):pass\nclass C(Base):\n def f(self,x):return '+transform+'\nprint(list(map(C().f,a)))'),
        ('coroutines','async def f(x):return '+transform+'\nasync def g():return [await f(x) for x in a]\ntry:g().send(None)\nexcept StopIteration as e:print(e.value)'),
        ('heap','import heapq\nheapq.heapify(a)\nprint([heapq.heappop(a) for _ in range(len(a))])'),
        ('iteration','class C:\n def __iter__(self):yield from reversed(a)\nprint(list(zip(C(),a)))'),
        ('exception chaining','try:\n try:raise LookupError(a[0])\n except LookupError as e:raise TypeError(sum(a)) from e\nexcept Exception as e:print(e,e.__cause__)'),
        ('hash tables','from collections import Counter\nprint(Counter(x%4 for x in a).most_common())'),
        ('data model','class C:\n def __init__(self,x):self.x=x\n def __add__(self,y):return C(self.x-y.x)\nprint(sum(map(C,a),C(0)).x)')]
    elif i<9000:
        level='Expert' if i<7500 else 'Extreme'
        size=pick([5,6,7,8])
        p+=f'n={size}\na=[(x*x+{n})%23 for x in a]\n'
        if i>=7500:
            p+='''def memo(f):
 cache={}
 def wrap(x):
  if x not in cache:cache[x]=f(x)
  return cache[x]
 return wrap
@memo
def paths(k):
 if k<2:return k+1
 return sum(paths(k-j) for j in (1,2))
def stream():
 for i,x in enumerate(a):
  yield from ((paths((x+i+j)%14)+x)%31 for j in range(3))
b=list(stream())
a=b
'''
        p+='''W=[[0 if i==j else (a[(i*n+j)%len(a)]+i*j)%19+1 for j in range(n)] for i in range(n)]
'''
        variants=[
        ('Floyd-Warshall','for k in range(n):\n for i in range(n):\n  for j in range(n):W[i][j]=min(W[i][j],W[i][k]+W[k][j])\nprint(W[0])'),
        ('Dijkstra','import heapq\nd=[0]+[999]* (n-1)\nh=[(0,0)]\nwhile h:\n c,u=heapq.heappop(h)\n if c!=d[u]:continue\n for v,w in enumerate(W[u]):\n  if c+w<d[v]:d[v]=c+w;heapq.heappush(h,(c+w,v))\nprint(d)'),
        ('Bellman-Ford','d=[0]+[999]*(n-1)\nfor _ in range(n-1):\n for i in range(n):\n  for j in range(n):d[j]=min(d[j],d[i]+W[i][j])\nprint(d)'),
        ('A star','import heapq\nh=[(0,0,0)]\nseen=set()\nwhile h:\n _,c,u=heapq.heappop(h)\n if u==n-1:print(c);break\n if u in seen:continue\n seen.add(u)\n for v,w in enumerate(W[u]):heapq.heappush(h,(c+w+int(v!=n-1),c+w,v))'),
        ('grid DP','for i in range(n):\n for j in range(n):\n  if i+j:W[i][j]+=min(W[i-1][j] if i else 999,W[i][j-1] if j else 999)\nprint(W[-1][-1])'),
        ('matrix','print([[sum(x*y for x,y in zip(row,col)) for col in zip(*W)] for row in W])'),
        ('geometry','p=list(zip(a,a[1:]))\nprint(abs(sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))))'),
        ('backtracking','def visit(i,used):\n if i==4:return 1\n return sum(visit(i+1,used|{j}) for j in range(n) if j not in used and W[i][j]%3)\nprint(visit(0,set()))'),
        ('knapsack','dp=[0]*51\nfor w,v in zip(a,a[1:]):\n for j in range(50,w-1,-1):dp[j]=max(dp[j],dp[j-w]+v)\nprint(dp[-1])'),
        ('bitset','bits=1\nfor x in a:bits|=bits<<x\nprint(bits.bit_count(),(bits>>37)&7)'),
        ('binary tree','def walk(i):\n if i<len(a):yield from walk(i*2+1);yield a[i];yield from walk(i*2+2)\nprint(list(walk(0)))'),
        ('numerical','from fractions import Fraction\nprint(sum(Fraction(v+1,i+1) for i,v in enumerate(a)))')]
    else:
        level='Stability and security'
        variants=[('blocked file',"""try:open('private-'+str(sum(a)),'w')
except OSError:print('blocked')"""),('blocked network',"""try:
 import socket
 socket.socket()
except (OSError,ImportError):print('blocked')"""),('blocked process',"import os\nprint(hasattr(os,'system') or hasattr(os,'fork'))"),('recursion limit','def f(x):return f(x+1)\ntry:f(a[0])\nexcept RecursionError:print("limited")'),('unicode','print("λ漢字"*len(a))'),('large output','print(str(a)*100)'),('isolation','import os\nprint(os.getenv("USERNAME"),os.getenv("USERPROFILE"))'),('read-only','try:open("/runtime/lib/probe"+str(a[0]),"w")\nexcept OSError:print("blocked")')]
    topic,body=pick(variants)
    if i>=9000 and topic not in ('unicode','large output'):
        pre='print(sum(a))\n'
        return level,topic,p+pre+body,str(sum(a))+'\n'+{'recursion limit':'limited','blocked process':'False','isolation':'None None'}.get(topic,'blocked')+'\n'
    if i<9000:
        p+=pick(['','a.reverse()\n','a=a[1:]+a[:1]\n','a=sorted(a)\n'])
    program=p+body
    return level,topic,program,trusted(program)
def monitor():
    proc=psutil.Process()
    with (base/'metrics.csv').open('a',newline='') as f:
        while True:
            try:
                gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu,temperature.gpu','--format=csv,noheader,nounits'],creationflags=subprocess.CREATE_NO_WINDOW).decode().strip().split(', ')
            except Exception:gpu=['','','']
            csv.writer(f).writerow([time.time(),proc.memory_info().rss,psutil.cpu_percent(),proc.cpu_percent(),psutil.virtual_memory().available,*gpu]);f.flush()
            time.sleep(3)
if __name__=='__main__':
    threading.Thread(target=monitor,daemon=True).start()
    path=base/'cases.jsonl'
    done={json.loads(line)['id'] for line in path.open()} if path.exists() else set()
    with path.open('a',encoding='utf8') as f:
        for i in range(10000):
            if i in done:continue
            level,topic,q,expected=make(i)
            start=time.perf_counter()
            try:actual=solver.solve(dict(prompt=q,mode='Output Only'))
            except Exception as ex:actual=repr(ex)
            record=dict(id=i,difficulty=level,topic=topic,passed=actual==(expected or '(no output)'),ms=round(1000*(time.perf_counter()-start),3))
            if not record['passed']:record.update(question=q,expected=expected,actual=actual)
            f.write(json.dumps(record)+'\n')
            if i%10==9:f.flush()
            if i%500==499:print(i+1,flush=True)
