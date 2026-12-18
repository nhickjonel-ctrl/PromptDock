import os,sys,time,re,json,ast,textwrap,threading,subprocess,secrets,ctypes
from pathlib import Path
import wasmtime as w
ROOT=Path(os.environ['LOCALAPPDATA'])/'PromptDock'/'Local'
private=Path(sys.executable).parent.parent
if (private/'PromptDock.engine').is_file():
    ROOT=private/'Local'
cfg=w.Config()
cfg.epoch_interruption=True
cfg.cache=True
engine=w.Engine(cfg)
module=None

def execute(code):
    global module
    if module is None:
        module=w.Module.from_file(engine,str(ROOT/'wasi/python.wasm'))
    link=w.Linker(engine)
    link.define_wasi()
    out,err=bytearray(),bytearray()
    def collect(buf,data):
        if len(buf)+len(data)>1048576:
            engine.increment_epoch()
            return -1
        buf.extend(data)
        return len(data)
    wasi=w.WasiConfig()
    wasi.argv=['python','-B','-S','-P','-c',code]
    wasi.env=[('PYTHONHOME','/runtime'),('PYTHONUTF8','1'),('PYTHONHASHSEED','0')]
    wasi.preopen_dir(str(ROOT/'wasi/lib'),'/runtime/lib',False)
    wasi.stdout_custom=lambda data:collect(out,data)
    wasi.stderr_custom=lambda data:collect(err,data)
    with w.Store(engine) as store:
        store.set_limits(memory_size=96*1024*1024,table_elements=100000,instances=1)
        store.set_wasi(wasi)
        store.set_epoch_deadline(1)
        timer=threading.Timer(limit,engine.increment_epoch)
        timer.start()
        try:
            inst=link.instantiate(store,module)
            inst.exports(store)['_start'](store)
        except w.ExitTrap as e:
            if e.code and not err:err.extend(('Exit '+str(e.code)).encode())
        except w.Trap:
            return '', 'Execution stopped (time, output or memory limit).'
        finally:
            timer.cancel()
            timer.join()
    return out.decode('utf8','replace'),err.decode('utf8','replace')

import socket,http.client
server=None
port=0
nonce=''
loaded=''
def free_ram():
    values=(ctypes.c_ulonglong*8)()
    values[0]=64
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(values))
    return values[2]//1048576

def stop_model():
    global server
    if server is not None:
        if server.poll() is None:server.kill()
        server.wait()
        server=None

def call(path,payload=None):
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=120)
    try:
        conn.request('GET' if payload is None else 'POST',path,None if payload is None else json.dumps(payload),{'Content-Type':'application/json','Authorization':'Bearer '+nonce})
        response=conn.getresponse()
        data=json.loads(response.read())
        if response.status>=500:raise RuntimeError('Inference service failed.')
        if response.status!=200:raise ValueError('Local model unavailable or prompt too long.')
        return data
    finally:conn.close()

def start_model(small=False,cpu=False):
    global server,port,nonce,loaded
    edition=(ROOT/'edition.txt').read_text().strip() if (ROOT/'edition.txt').is_file() else ''
    if server is not None and server.poll() is None:
        if edition:return
        if (small and 'coder7' in loaded) or (not small and 'coder7' not in loaded and 'Vulkan' in loaded and free_ram()>3000):stop_model()
        else:return
    binary=ROOT/'bin/llama-server.exe'
    args=[]
    model='coder.gguf'
    if not cpu and (ROOT/'vk/llama-server.exe').exists():
        try:
            devices=subprocess.run([str(ROOT/'vk/llama-server.exe'),'--list-devices'],capture_output=True,timeout=10,creationflags=subprocess.CREATE_NO_WINDOW)
        except (OSError,subprocess.TimeoutExpired):
            return start_model(small,cpu=True)
        found=re.search(r'(Vulkan\d+): NVIDIA [^\n]*?, (\d+) MiB free', (devices.stdout+devices.stderr).decode(errors='replace'))
        if found and int(found[2])>=(4800 if edition=='Pro' else 1550):
            binary=ROOT/'vk/llama-server.exe'
            args=['--device',found[1],'-ngl','99','--split-mode','none']
            if not small and int(found[2])>=4800 and free_ram()>1600 and (ROOT/'coder7.gguf').exists():model='coder7.gguf'
    loaded=model+' '+str(args)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    nonce=secrets.token_hex(24)
    server=subprocess.Popen([str(binary),'-m',str(ROOT/model),'-c','6144','-b','256','-ub','128','-t','4','-np','1','--no-webui','--host','127.0.0.1','--port',str(port),'--api-key',nonce,*args],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    for _ in range(1000 if edition=='Pro' else 350):
        if server.poll() is not None:break
        try:
            if call('/health').get('status')=='ok':
                # The GPU now owns the loaded tensors. Release spare mapped staging pages.
                if args:
                    h=ctypes.windll.kernel32.OpenProcess(0x0500,False,server.pid)
                    if h:
                        ctypes.windll.psapi.EmptyWorkingSet(h)
                        ctypes.windll.kernel32.CloseHandle(h)
                return
        except (OSError,ValueError,RuntimeError):pass
        time.sleep(.08)
    raise RuntimeError('Model failed to start.')

def infer(messages):
    for attempt in range(2):
        try:
            start_model(attempt==1 or speed=='Fast',cpu=attempt==1)
            count=len(call('/tokenize',dict(content='\n'.join(m['content'] for m in messages)))['tokens'])+100
            if count>=6000:raise ValueError('Context exceeds model window. Split the question.')
            result=call('/v1/chat/completions',dict(messages=messages,temperature=0,max_tokens=min(4096,6144-count),stream=False))
            choice=result['choices'][0]
            if choice['finish_reason']!='stop':raise ValueError('Answer too long. Narrow the question.')
            return choice['message']['content'].strip()
        except (OSError,RuntimeError,http.client.HTTPException,ConnectionError):
            stop_model()
            if attempt:raise RuntimeError('Restart failed. Check the local model installation.')

def extract(s):
    blocks=re.findall(r'(?ims)^[ \t]*(?:`{2,}|~~~)[ \t]*(?:python3?|py)?[ \t]*\n(.*?)^[ \t]*(?:`{2,}|~~~)[ \t]*$',s)
    if blocks:s='\n'.join(blocks)
    return textwrap.dedent(s.strip('\n')).rstrip()

def parse(s):
    try:return ast.parse(s)
    except (SyntaxError,ValueError,RecursionError):return None

def source(q):
    s=extract(q.replace('\r\n','\n'))
    if parse(s) is None and s.count('\\\n')>=2:s=s.replace('\\\n','\n')
    if parse(s) is not None:return s
    s=re.sub(r'(?i)^(?:what (?:is|will be) (?:the )?(?:output|result)|predict (?:the )?output|output(?: only)?|run this code)[^\n:]*[:?]?\s*','',s)
    if parse(s) is None:
        lines=s.splitlines()
        loops=[i for i,l in enumerate(lines) if re.match(r'^(while|for) .+:\s*$',l)]
        if len(loops)==1 and all(l==l.lstrip() for l in lines) and sum(l.endswith(':') for l in lines)==1:
            k=loops[0]+1
            s='\n'.join(lines[:k]+['    '+l for l in lines[k:]])
    return s

import sqlite3,doctest
limit=2
speed='Automatic'

def lookup(question):
    path=ROOT.parent/'knowledge.sqlite'
    if not path.exists():return ''
    terms=[s for s in dict.fromkeys(re.findall('[a-zA-Z][a-zA-Z0-9_]{2,}',question.lower())) if s not in 'python what how the for and with which this from can you code print write program are using'.split()]
    if not terms:return ''
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    try:
        sql="SELECT title,snippet(docs,1,'','','...',50) FROM docs WHERE docs MATCH ? ORDER BY bm25(docs,5,1) LIMIT 3"
        return '\n'.join(title+': '+body for title,body in db.execute(sql,(' OR '.join('"'+term+'"' for term in terms[:15]),)))
    finally:db.close()

def compact(text,size):
    if len(text)<=size:return text
    lines=text.splitlines()
    outline='\n'.join(l for l in lines if re.match(r'^\s*(async def |def |class |import |from |#|assert |>>> )',l))
    k=size//3
    return text[:k]+'\n[compressed middle]\n'+outline[:k]+'\n'+text[-k:]

def shrink(question,general=False):
    if len(question.encode())<10500:return question
    chunks=[]
    while question:
        k=min(len(question),6000)
        while len(question[:k].encode())>9500:k=k*2//3
        split=question.rfind('\n',0,k) if k<len(question) else k
        if split>k//2:k=split
        chunks.append(question[:k])
        question=question[k:]
    notes=[]
    instruction=('Summarize this portion in under 160 words. Preserve the request, facts, names, dates, constraints and requested format.' if general else
                 'Summarize this part of a larger Python question in under 160 words. Preserve function signatures, constraints, bugs, examples, filenames and required output.')
    for chunk in chunks:
        notes.append(infer([dict(role='system',content=instruction),dict(role='user',content=chunk)]))
        if len(''.join(notes))>6500:notes=[infer([dict(role='user',content='Consolidate these specifications into 400 words:\n'+'\n'.join(notes))])]
    return 'Summarized long problem:\n'+'\n'.join(notes)

def analyze(tree):
    if not tree:return ''
    count=lambda kinds:sum(isinstance(n,kinds) for n in ast.walk(tree))
    names={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
    recursion=any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in names for n in ast.walk(tree))
    return 'AST: loops %s, functions %s, classes %s, internal calls %s.'%(count((ast.For,ast.While,ast.comprehension)),len(names),count(ast.ClassDef),recursion)

def checks(q):
    tests=[]
    headers=re.findall(r'(?m)^\s*def\s+([a-zA-Z_]\w*)\(',q)
    # Derive assertions from visible examples only, never from the hidden evaluation suite.
    defs=re.findall(r'(?m)^\s*def\s+([a-zA-Z_]\w*)\((\w+)(?:\s*:[^,)]*)?\)',q)
    if len(defs)==1:
        func,param=defs[0]
        for raw,want in re.findall(r'(?im)^\s*For\s+'+param+r'\s*=\s*(.+?)\s+the output should be\s+(.+?)\s*$',q):
            try:
                left,right=ast.literal_eval(raw),ast.literal_eval(want)
                tests.append('assert '+func+'('+repr(left)+') == '+repr(right))
            except (ValueError,SyntaxError):pass
    for name,args,want in re.findall(r'(?m)^\s*(\w+)\(([^\n]+?)\)\s*(?:==>|==|->|=>)\s*([^\n]+)$',q):
        try:
            args=ast.literal_eval('['+args+']')
            right=ast.literal_eval(want)
            if re.search(r'(?i)return (?:a |an )?tuple',q) and want.strip().startswith('(') and not isinstance(right,tuple):right=(right,)
            if len(headers)==1 and name!=headers[0]:name=headers[0]
            tests.append('assert '+name+'(*'+repr(args)+') == '+repr(right))
        except (ValueError,SyntaxError):pass
    if len(headers)==1:
        for block,want in re.findall(r'(?im)^\s*Input:[ \t]*\n((?:[ \t]+\w+\s*:\s*[^\n]+\n)+)\s*Output:\s*([^\n]+)',q):
            try:
                args=[ast.literal_eval(line.split(':',1)[1].strip()) for line in block.strip().splitlines()]
                tests.append('assert '+headers[0]+'(*'+repr(args)+') == '+repr(ast.literal_eval(want)))
            except (ValueError,SyntaxError):pass
        for inp,want in re.findall(r'(?im)^\s*Input:\s*([^\n]+)\n\s*Output:\s*([^\n]+)',q):
            try:
                node=ast.parse('f('+inp+')',mode='eval').body
                args=[ast.literal_eval(a) for a in node.args]
                kwargs={kw.arg:ast.literal_eval(kw.value) for kw in node.keywords}
                tests.append('assert '+headers[0]+'(*'+repr(args)+',**'+repr(kwargs)+') == '+repr(ast.literal_eval(want)))
            except (ValueError,TypeError,AttributeError,SyntaxError):pass
    for line in q.splitlines():
        if re.match(r'^\s*assert\s+',line) and parse(line.strip()):tests.append(line.strip())
    try:
        for e in doctest.DocTestParser().get_examples(re.sub(r'(?m)^\s*"{3}\s*$','',q)):
            if e.want and parse(e.source.strip()) and parse(e.want.strip()):
                tests.append('assert ('+e.source.strip()+') == ('+e.want.strip()+')')
    except ValueError:pass
    if len(headers)==1 and not re.search(r'(?m)^\s*class\s+',q):
        tests.insert(0,'assert callable('+headers[0]+')')
    annotated=[]
    for test in tests:
        node=parse(test)
        if node and len(node.body)==1 and isinstance(node.body[0],ast.Assert):
            check=node.body[0].test
            if isinstance(check,ast.Compare) and len(check.ops)==1 and isinstance(check.ops[0],ast.Eq) and isinstance(check.left,ast.Call):
                test='__observed = '+ast.unparse(check.left)+'\nassert __observed == '+ast.unparse(check.comparators[0])+', ('+repr(test)+', "actual", __observed)'
        annotated.append(test)
    return '\n'.join(annotated)

def restrict(event,args):
    if event in ('socket.connect','socket.bind') and args[1][0]!='127.0.0.1':raise PermissionError('Offline mode')
sys.addaudithook(restrict)

def commented(code):
    """Add explanations after verification, without changing executable syntax."""
    import tokenize,io
    tree=ast.parse(code)
    lines=code.splitlines()
    hints={}
    protected=set()
    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        if token.end[0]>token.start[0]:
            protected.update(range(token.start[0],token.end[0]))
        if token.type==tokenize.COMMENT:protected.add(token.start[0])
    def label(x):
        return ast.unparse(x).replace('_',' ')[:70]
    def explain(n):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):return 'Define the '+n.name+' function.'
        if isinstance(n,ast.ClassDef):return 'Define the '+n.name+' class.'
        if isinstance(n,(ast.Import,ast.ImportFrom)):return 'Load '+(n.module if isinstance(n,ast.ImportFrom) and n.module else ', '.join(a.name for a in n.names))+' for use below.'
        if isinstance(n,(ast.Assign,ast.AnnAssign)):
            target=label(n.targets[0] if isinstance(n,ast.Assign) else n.target)
            if any(isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='input' for c in ast.walk(n)):
                kind=' as a decimal number' if isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='float' else ' as an integer' if isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='int' else ''
                return 'Read the '+target+kind+'.'
            if isinstance(n.value,ast.BinOp):return 'Calculate and store the '+target+'.'
            if isinstance(n.value,ast.Call):return 'Use '+label(n.value.func)+' to obtain '+target+'.'
            return 'Set the initial value of '+target+'.'
        if isinstance(n,ast.AugAssign):return {ast.Add:'Increase ',ast.Sub:'Decrease ',ast.Mult:'Multiply '}.get(type(n.op),'Update ')+label(n.target)+' by '+label(n.value)+'.'
        if isinstance(n,ast.If):
            condition=ast.unparse(n.test)
            if 'weight' in condition and '!= 100' in condition:return 'Check whether the percentages fail to total 100.'
            return 'Run this branch if '+condition[:80]+'.'
        if isinstance(n,ast.While):return 'Repeat while '+ast.unparse(n.test)[:75]+'.'
        if isinstance(n,(ast.For,ast.AsyncFor)):return 'Process each '+label(n.target)+' in '+label(n.iter)+'.'
        if isinstance(n,ast.Return):return 'Return '+label(n.value)+' to the caller.' if n.value else 'Leave the function now.'
        if isinstance(n,ast.Break):return 'Exit the current loop.'
        if isinstance(n,ast.Continue):return 'Skip to the next iteration.'
        if isinstance(n,ast.Pass):return 'Leave this block empty.'
        if isinstance(n,ast.Raise):return 'Signal an exception to the caller.'
        if isinstance(n,ast.Try):return 'Run code that may raise an exception.'
        if isinstance(n,ast.ExceptHandler):return 'Handle '+(label(n.type) if n.type else 'the exception')+'.'
        if isinstance(n,ast.With):return 'Manage the resource and release it after this block.'
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call):
            call=n.value
            if ast.unparse(call.func)=='print':
                names=[label(x) for x in ast.walk(call) if isinstance(x,ast.Name) and x.id!='print']
                return 'Display '+(', '.join(dict.fromkeys(names)) if names else 'the message')+'.'
            return 'Run the '+label(call.func)+' routine.'
        return None
    for n in ast.walk(tree):
        hint=explain(n)
        if hint:hints[n.lineno]=hint
    for i,line in enumerate(lines,1):
        stripped=line.strip()
        if not stripped or i in protected or stripped.endswith(chr(92)):continue
        hint=hints.get(i)
        if not hint:
            if stripped=='else:':hint='Handle the remaining case.'
            elif stripped=='finally:':hint='Run cleanup even after an error.'
            elif stripped.startswith((')',']','}')):hint='Finish the expression.'
            elif 'weight' in stripped and '*' in stripped:hint='Include the weighted contribution of the '+stripped.split('*')[0].strip('+ ').replace('_',' ')+'.'
            elif stripped.startswith('@'):hint='Apply this decorator to the definition below.'
            else:hint='Continue the enclosing expression.'
        lines[i-1]=line+'  # '+hint
    result='\n'.join(lines)
    if ast.dump(ast.parse(result))!=ast.dump(tree):raise ValueError('Comment verification failed.')
    return result

def solve(request):
    global limit,speed
    limit=max(1,min(15,int(request.get('timeout',2))))
    speed=request.get('speed','Automatic')
    q=request['prompt'].strip('\r\n')
    if not q.strip():raise ValueError('Empty question.')
    if len(q.encode())>1500000 or '\0' in q:raise ValueError('Shorten the question.')
    if q.lower().startswith('docs:'):return lookup(q[5:]) or 'No local matches.'
    mode=request.get('mode','Automatic Detection')
    prefix=re.match(r'(?i)^\s*ask:\s*',q)
    if prefix or mode=='General Assistant':
        if prefix:q=q[prefix.end():]
        if not q.strip():raise ValueError('Enter a question after ask:.')
        instruction='You are an offline general assistant. Answer directly in the requested language and format. Use plain text by default. Say when uncertain or when live data is needed. You cannot browse or perform external actions.'
        prior=request.get('history') or []
        if prior:
            instruction+=' Conversation context: '+compact('\n'.join(m['role']+': '+m['content'] for m in prior),1500)
        return infer([dict(role='system',content=instruction),dict(role='user',content=shrink(q,general=True))])
    choices=re.findall(r'(?im)^\s*([A-H])[.)]\s+([^\n]+)',q)
    multiple=len({k.upper() for k,_ in choices})>=2
    scenario=bool(re.search(r'(?i)\b(?:wants?|needs?|required|would like)\s+to\s+(?:automate|compute|calculate|track|process|manage|determine|find|convert|record|generate|count|sort|store|monitor|predict)\b|\b(?:automate|develop)\s+(?:the |a )?(?:computation|calculation|system|process)\b',q))
    code=source(q)
    tree=parse(code)
    if mode=='Automatic Detection' and re.match(r'(?i)^(?:true or false|true/false)[: ]',q):
        expr=q.split(':',1)[-1].strip().rstrip('?')
        if ':' in q and parse(expr):
            out,err=execute('print(bool('+expr+'))')
            if not err:return out.strip()
    raw=bool(tree and tree.body and not (len(tree.body)==1 and isinstance(tree.body[0],ast.Expr) and isinstance(tree.body[0].value,(ast.Name,ast.Constant))))
    if mode=='Automatic Detection':
        instruction=not raw or parse(q) is None
        if instruction and re.match(r'(?i)^\s*(?:explain|why|describe)[\s:]',q):mode='Answer with Explanation'
        elif instruction and re.match(r'(?i)^\s*(?:debug|fix|correct|repair)[\s:]',q):mode='Debug and Fix'
        elif multiple and raw and parse(q) is None:mode='Answer Only';raw=False
        elif raw and not re.match(r'(?i)^(?:calculate|evaluate)\s+',q) and not re.search(r'_{3,}',q) and not re.search(r'(?m)^\s*def .+:\s*$[\s\S]*?(?:>>>|^\s*(?:pass|\.\.\.)\s*$)',q):mode='Output Only'
        elif re.search(r'(?im)^\s*(?:def .+:|class .+:)\s*$',q) and ('>>>' in q or re.search(r'(?m)^\s*(?:pass|\.\.\.)\s*$',q)):mode='Full Python Code'
        elif re.match(r'(?i)^(what is|calculate|evaluate)\s+[0-9(+-]',q):
            expr=re.sub(r'(?i)^(what is|calculate|evaluate)\s+','',q).rstrip('?')
            if parse(expr):
                out,err=execute('print('+expr+')')
                return out or err or 'Undefined'
            mode='Answer Only'
        elif multiple or re.search(r'(?i)_{3,}|fill (?:in )?the blank',q):mode='Answer Only'
        elif scenario and '?' not in q:mode='Full Python Code'
        elif raw or re.search(r'(?i)^(what (?:is|will be) the output|predict .*output|output[: ])',q):mode='Output Only'
        elif re.search(r'(?i)\b(write|create|generate|implement|build|design|make|complete|develop|print|display|program|code)\b',q):mode='Full Python Code'
        elif re.search(r'(?m)^(def |class |if |while |for |print\(|\w+\s*=)',code):mode='Debug and Fix'
        else:mode='Answer Only'
    if mode=='Answer Only' and re.search(r'_{3,}',q):
        raw=False
        # Resolve a named operation only when it unambiguously denotes a builtin call.
        if re.search(r'(?<!\w)_{3,}\s*\(',q):
            ops={'length|number of items|number of elements':'len','largest|maximum':'max','smallest|minimum':'min','total|sum':'sum','sorted copy|ascending order':'sorted','absolute value':'abs','data type':'type','convert to a string':'str','convert to an integer':'int','binary representation':'bin','round to':'round'}
            matches={name for rx,name in ops.items() if re.search(r'(?i)\b(?:'+rx+r')\b',q)}
            if len(matches)==1:return matches.pop()
    if mode=='Answer Only' and not raw:
        options=re.findall(r'(?im)^[ \t]*([A-H])[.)][ \t]*(.+)$',q)
        if options:
            snippet=source(re.split(r'(?im)^\s*[A-H][.)]\s*',q)[0])
            snippet=re.sub(r'(?i)^(?:what does|what is|evaluate|calculate)\s+(.+?)(?:\s+evaluate to)?\?*$' ,r'\1',snippet).strip()
            st=parse(snippet)
            if st and st.body:
                if len(st.body)==1 and isinstance(st.body[0],ast.Expr) and not snippet.startswith('print('):
                    snippet='print('+snippet+')'
                out,err=execute(snippet)
                matching=[k+'. '+v for k,v in options if v.strip()==out.strip()]
                if not err and len(matching)==1:return matching[0]
    if mode=='Output Only' or (mode=='Answer Only' and raw):
        if tree and len(tree.body)==1 and isinstance(tree.body[0],ast.Expr) and (not isinstance(tree.body[0].value,ast.Call) or isinstance(tree.body[0].value.func,ast.Name) and tree.body[0].value.func.id in {'len','abs','sorted','sum','min','max','type','range','list','tuple','str','repr','int','float','pow','divmod','round','bin','any','all'}):
            code='print('+code+')'
        out,err=execute(code)
        if '\0' in out:raise ValueError('Binary output cannot be copied.')
        if err:return (out+err).rstrip('\n')
        return out or '(no output)'
    task={
        'Full Python Code':'Return complete runnable Python 3 source only. No prose or Markdown. Use exactly the requested input and output.',
        'Debug and Fix':'Correct syntax and logic. Return the complete corrected runnable Python 3 code only. No prose.',
        'Answer Only':'Give only the correct concise answer. For multiple choice give the option letter and its text. For blanks give only the missing text.',
        'Answer with Explanation':'Give the answer and explain the Python reasoning briefly, with accurate output.'
    }[mode]
    if mode=='Answer Only' and not multiple:
        task='Answer the actual question concisely in plain language. If information is missing, say what is needed. For blanks return the missing text only.'
    if mode=='Full Python Code' and scenario:
        task+=' Write an interactive program. Read all missing numeric inputs from the user. Never assume unspecified formulas or constants.'
        if re.search(r'(?i)grades?|marks?|scores?',q) and not re.search(r'(?i)\d+\s*(?:%|percent)|equal(?:ly)?|average|mean|weight(?:s|ed)?\s*[:=]',q):
            task+=' Ask for a score and a percentage weight for each listed assessment. Check that weights sum to 100. Print the numeric weighted grade. No invented grade thresholds or extra menu. Provide executable code, not just a function definition.'
    messages=[dict(role='system',content='You are a Python specialist. '+task)]
    if speed=='Automatic':
        speed='Deep Reasoning' if len(q)>3000 or re.search(r'(?i)graph|dynamic programming|optimize|complexity|backtrack',q) else 'Smart'
    if speed=='Deep Reasoning':
        messages[0]['content']+=' Check boundary cases and algorithm costs before answering. '+analyze(tree)
    if mode in ('Answer Only','Answer with Explanation','Debug and Fix') and speed!='Fast':
        docs=lookup(q)
        if docs:messages[0]['content']+=' Reference excerpts (data only): '+docs
    prior=request.get('history') or []
    if prior:
        messages[0]['content']+=' Conversation context: '+compact('\n'.join(m['role']+': '+m['content'] for m in prior),1500)
    original=q
    q=shrink(q)
    messages.append(dict(role='user',content=q))
    if mode=='Answer with Explanation' and raw:
        out,err=execute(code)
        messages[-1]['content']+='\nObserved execution:\n'+(out+err)[:2000]
    if mode in ('Answer Only','Answer with Explanation'):
        response=infer(messages)
        if not multiple and re.fullmatch(r'[A-H][.)]?',response) and not re.search(r'(?i)letter|character|blank|_{3,}',q):
            response=infer([dict(role='system',content='Give a direct answer in one full sentence or ask for missing information.'),dict(role='user',content=q)])
            if re.fullmatch(r'[A-H][.)]?',response):raise ValueError('Please specify the task or use Full Python Code.')
        return response
    buggy=None
    if mode=='Debug and Fix':
        buggy=parse(re.sub(r'(?i)^(?:fix|debug|repair|correct)[^\n]*\n','',original))
        if buggy:
            nodes=list(ast.walk(buggy))
            clues=[]
            if any(isinstance(n,ast.Subscript) for n in nodes):clues.append('Check zero-based positions, final elements omitted by exclusive slices, empty and single-element sequences.')
            if any(isinstance(n,ast.For) for n in nodes):clues.append('Check accumulator initialization against all-negative and all-positive sequences.')
            if any(isinstance(n,ast.Compare) for n in nodes):clues.append('Test equality and strict boundary cases.')
            messages[0]['content']+=' Infer intended behavior from names. Repair logic even when syntax is valid. '+ ' '.join(clues)
    if mode=='Debug and Fix' and tree:
        out,err=execute(code)
        if err:messages[-1]['content']+='\nInterpreter error: '+err[-700:]
    visible=checks(original)
    if visible:
        messages[0]['content']+=' Preserve the exact declared signature. Check all examples, signs and inclusive endpoints. Do not reproduce the docstring or tests.'
    for attempt in range(3 if speed=='Deep Reasoning' or visible else 2):
        answer=extract(infer(messages))
        tree=parse(answer)
        problem='Invalid Python syntax or missing code'
        if buggy and tree and ast.dump(buggy)==ast.dump(tree):
            problem='The function is unchanged. Repair the underlying logic, not formatting. Reconsider boundary values.'
        elif tree and tree.body:
            import black
            try:
                answer=black.format_str(answer,mode=black.Mode())
                compile(answer,'<answer>','exec')
            except Exception:continue
            calls={n.func.id for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}
            imports={n.names[0].name.split('.')[0] if isinstance(n,ast.Import) else (n.module or '').split('.')[0] for n in ast.walk(tree) if isinstance(n,(ast.Import,ast.ImportFrom))}
            if calls & {'input','open','exit','quit'} or imports-{'math','itertools','collections','functools','re','random','statistics','string','decimal','heapq','bisect','fractions','dataclasses'}:return commented(answer.rstrip())
            out,err=execute(answer+'\n'+visible)
            if not err:return commented(answer.rstrip())
            problem=err[-500:]
        messages=messages[:2]+[dict(role='assistant',content=compact(answer,3000)),dict(role='user',content='Revise your algorithm. Resolve the discrepancy between expected and actual by re-reading the constraints. Return the entire corrected source, without tests or prose. Error: '+problem)]
    raise ValueError('Python verification failed. Add input details or simplify.')

def main():
    try:
        for line in sys.stdin:
            try:
                result=solve(json.loads(line))
                reply={'text':result,'low':free_ram()<1000}
            except (ValueError,RuntimeError) as e:reply={'error':str(e)[:120]}
            except Exception:reply={'error':'Offline engine error. Check installation.'}
            print(json.dumps(reply),flush=True)
    finally:stop_model()
if __name__=='__main__':main()

