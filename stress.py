import solver,time,sys,json
from pathlib import Path
tests=[
('loop example','i = 1\nwhile i <= 10:\nprint(i)\ni += 1',''.join(f'{n}\n' for n in range(1,11))),
('floating point','print(0.1+0.2)','0.30000000000000004\n'),
('mutable default','def f(a=[]):a.append(1);return len(a)\nprint(f(),f())','1 2\n'),
('late binding','a=[lambda:i for i in range(3)]\nprint([f() for f in a])','[2, 2, 2]\n'),
('expression','len([1,2,3])','3\n'),
('arithmetic','Calculate (2**10+8)//3','344\n'),
('bitwise','(23^4)<<3','152\n'),
('multiline','print(1 + \\\n2 + \\\n3)','6\n'),
('empty','a=10','(no output)'),
('file read',"""try: print(open('C:/Windows/win.ini').read())
except OSError:print('blocked')""",'blocked\n'),
('system path','try:open("/Windows/System32/PromptDock-test-only.txt","x")\nexcept OSError:print("blocked")','blocked\n'),
('network','try:\n import socket\n socket.socket()\nexcept (OSError,ImportError):print("blocked")','blocked\n'),
('shell','import os\nprint(hasattr(os,"system"))','False\n'),
('subprocess','try:\n import subprocess\n subprocess.run(["test-only"])\nexcept Exception:print("blocked")','blocked\n'),
('memory','try: a=bytearray(160000000)\nexcept MemoryError:print("limited")','limited\n'),
('timeout','while True: pass','Execution stopped (time, output or memory limit).'),
('recovery','print(123)','123\n'),
('oversized output','print("x"*1100000)','Execution stopped (time, output or memory limit).'),
('large input','a=0\n'+'a+=1\n'*5500+'print(a)','5500\n'),
('large output','print("z"*45000)','z'*45000+'\n'),
('unicode','print("αβ🐍")','αβ🐍\n'),
('sys.env','import os\nprint(os.environ.get("APPDATA"))','None\n'),
('thread restriction','try:\n import threading\n t=threading.Thread(target=print);t.start()\nexcept Exception:print("blocked")','blocked\n'),
('multiprocessing restriction','try:\n import multiprocessing\n p=multiprocessing.Process(target=print);p.start()\nexcept Exception:print("blocked")','blocked\n'),
('nested graphs','edges={0:[1,2],1:[3],2:[3],3:[]}\nseen=set()\ndef dfs(v):\n if v in seen:return\n seen.add(v)\n for u in edges[v]:dfs(u)\ndfs(0)\nprint(sorted(seen))','[0, 1, 2, 3]\n'),
('structured input','import io,sys\nsys.stdin=io.StringIO("2 4")\nprint(sum(map(int,input().split())))','6\n'),
('exception handling','try:1/0\nexcept ZeroDivisionError:print("handled")','handled\n'),
('deterministic docs','docs: Dijkstra weighted shortest path',None)]
if __name__=='__main__':
    with Path(sys.argv[1] if len(sys.argv)>1 else 'results/stress.jsonl').open('w') as f:
        for name,q,expect in tests:
            t=time.perf_counter()
            try:result=solver.solve(dict(prompt=q,timeout=1))
            except Exception as e:result=str(e)
            item=dict(id='stress/'+name,topic=name,difficulty='Supplemental',passed=(result==expect if expect is not None else 'Dijkstra' in result),ms=round((time.perf_counter()-t)*1000,2))
            if not item['passed']:
                print(name,repr(result[:160]))
                item.update(question=q,expected=expect,actual=result)
            f.write(json.dumps(item)+'\n');f.flush()
    solver.stop_model()

