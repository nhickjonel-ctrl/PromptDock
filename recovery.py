import solver,time,os,sys,psutil,json
from pathlib import Path
def record(name,ok):
    item=dict(id='recovery/'+name,difficulty='Recovery',topic=name,passed=bool(ok),ms=round(1000*(time.perf_counter()-start),2))
    print(item,flush=True)
    f.write(json.dumps(item)+'\n');f.flush()
with Path('results/recovery.jsonl').open('w') as f:
    try:
        start=time.perf_counter()
        try:
            sys.audit('socket.connect',None,('192.0.2.1',443))
            record('external socket audit block',False)
        except PermissionError:record('external socket audit block',True)
        start=time.perf_counter()
        result=solver.solve(dict(prompt='print(sum(range(11)))'))
        record('no model for simple output',result=='55\n' and solver.server is None)
        start=time.perf_counter()
        q='Which data structure follows FIFO?\nA. Queue\nB. Stack'
        result=solver.solve(dict(prompt=q,speed='Fast'))
        record('fast local answer',result.startswith('A') and 'coder.gguf' in solver.loaded)
        start=time.perf_counter()
        prev=solver.server.pid
        conns=psutil.Process(prev).net_connections()
        record('server only on loopback',bool(conns) and all(c.laddr.ip=='127.0.0.1' for c in conns))
        solver.server.kill();solver.server.wait()
        start=time.perf_counter()
        result=solver.solve(dict(prompt=q,speed='Fast'))
        record('model crash and restart',solver.server.pid!=prev and result.startswith('A'))
        start=time.perf_counter()
        ans=solver.solve(dict(prompt='Write a Python program that prints 1 through 10 using a while loop, one number per line.',mode='Full Python Code',speed='Fast'))
        out,err=solver.execute(ans)
        record('formatted Python',out==''.join(str(i)+'\n' for i in range(1,11)) and not err and 'while' in ans and '\n    ' in ans)
        start=time.perf_counter()
        result=solver.solve(dict(prompt='Fill in the blank to compute the length of a list: ___([2,3,4])',speed='Fast'))
        record('blank completion','len' in result)
        start=time.perf_counter()
        result=solver.solve(dict(prompt='print(3 * 4)',mode='Answer with Explanation',speed='Fast'))
        record('explanation mentions verified output','12' in result)
    finally:solver.stop_model()
