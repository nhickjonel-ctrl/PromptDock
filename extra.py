import solver,time,json,random,math
from pathlib import Path
def cases():
    rng=random.Random(982034)
    for i in range(100):
        a,b,c=rng.sample(range(1,100),3)
        expr,val=rng.choice([(f'({a}+{b})*{c}',(a+b)*c),(f'{a}**2 + {b}**2',a*a+b*b),(f'{a} % {b}',a-b*(a//b)),(f'{a} // {b}',math.floor(a/b)),(f'({a} << 2) | {b}',(4*a)|b)])
        if i%4==0:
            choices=[val,val+1,-val-1,val+2]
            rng.shuffle(choices)
            yield 'computed MCQ','What does '+expr+' evaluate to?\n'+'\n'.join(chr(65+j)+'. '+str(v) for j,v in enumerate(choices)),chr(65+choices.index(val))+'. '+str(val)
        elif i%4==1:yield 'true false','True or false: '+expr+' > '+str(c),str(val>c)
        else:yield 'math','Calculate '+expr,str(val)+'\n'
    yield 'multiple modules in memory','''import sys,types
a=types.ModuleType("inventory")
exec("prices={'a':2,'b':3}",a.__dict__)
sys.modules["inventory"]=a
b=types.ModuleType("checkout")
exec("from inventory import prices\\ndef total(order):return sum(prices[key]*n for key,n in order.items())",b.__dict__)
sys.modules["checkout"]=b
from checkout import total
print(total(dict(a=4,b=8)))''','32\n'
    yield 'hundreds of lines','\n'.join(f'def step{i}(x):return x+{i}' for i in range(300))+'\nvalue=0\n'+'\n'.join(f'value=step{i}(value)' for i in range(300))+'\nprint(value)','44850\n'
    yield 'large stream','print(sum(x*x for x in range(50000)))',str(49999*50000*99999//6)+'\n'
    yield 'C3 hierarchy','''class Root:
 def f(self):return ['root']
class A(Root):
 def f(self):return ['A']+super().f()
class B(Root):
 def f(self):return ['B']+super().f()
class C(A,B):pass
class D(B):pass
class E(C,D):pass
print(*E().f())''','A B root\n'
    yield 'late closures and mutation','''def outer():
 a=[]
 return [lambda k=k:(a.append(k),sum(a))[1] for k in range(5)]
f=outer()
print(f[2](),f[3](),f[1]())''','2 5 6\n'
    yield 'coroutine scheduling','''class Pause:
 def __await__(self):yield
async def run(i):
 print(i)
 await Pause()
 print(i+1)
tasks=[run(1),run(3)]
for t in tasks:t.send(None)
for t in tasks[::-1]:
 try:t.send(None)
 except StopIteration:pass''','1\n3\n4\n2\n'
    yield 'regression continuation','print((5 + \\\n3)*2)','16\n'
    yield 'whitespace','print("  spaced   ")','  spaced   \n'
if __name__=='__main__':
    with Path('results/extra.jsonl').open('w') as f:
        for i,(topic,q,expected) in enumerate(cases()):
            t=time.perf_counter()
            try:actual=solver.solve(dict(prompt=q))
            except Exception as e:actual=str(e)
            item=dict(id='extra/'+str(i),difficulty='Supplemental',topic=topic,passed=actual==expected,ms=round(1000*(time.perf_counter()-t),2))
            if actual!=expected:
                print(topic,repr(actual[:100]))
                item.update(question=q,expected=expected,actual=actual)
            f.write(json.dumps(item)+'\n')
    solver.stop_model()
