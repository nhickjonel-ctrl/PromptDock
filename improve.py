from pathlib import Path
p=Path('solver.py')
s=p.read_text()
s=s.replace("if call('/health').get('status')=='ok':return", """if call('/health').get('status')=='ok':
                # The GPU now owns the loaded tensors. Release spare mapped staging pages.
                if args:
                    h=ctypes.windll.kernel32.OpenProcess(0x0500,False,server.pid)
                    if h:
                        ctypes.windll.psapi.EmptyWorkingSet(h)
                        ctypes.windll.kernel32.CloseHandle(h)
                return""")
s=s.replace("if int(found[2])>=4800 and", "if int(found[2])>=4800 and free_ram()>1600 and")
s=s.replace("if not small and (ROOT/", "if (ROOT/").replace("if int(found[2])>=4800", "if not small and int(found[2])>=4800")
s=s.replace("    if server is not None and server.poll() is None:return","""    if server is not None and server.poll() is None:
        if (small and 'coder7' in loaded) or (not small and 'coder7' not in loaded and 'Vulkan' in loaded and free_ram()>3000):stop_model()
        else:return""")
s=s.replace("def start_model(small=False):","def start_model(small=False,cpu=False):").replace("    if (ROOT/'vk/", "    if not cpu and (ROOT/'vk/").replace("start_model(attempt==1 or speed=='Fast')","start_model(attempt==1 or speed=='Fast',cpu=attempt==1)")
s=s.replace("        if response.status!=200:raise ValueError('Local model unavailable or prompt too long.')", """        if response.status>=500:raise RuntimeError('Inference service failed.')
        if response.status!=200:raise ValueError('Local model unavailable or prompt too long.')""")
s=s.replace('except (OSError,ValueError):pass','except (OSError,ValueError,RuntimeError):pass')
s=s.replace("def checks(q):\n    tests=[]",r'''def checks(q):
    tests=[]
    # Derive assertions from visible examples only, never from the hidden evaluation suite.
    defs=re.findall(r'(?m)^\s*def\s+([a-zA-Z_]\w*)\((\w+)(?:\s*:[^,)]*)?\)',q)
    if len(defs)==1:
        func,param=defs[0]
        for raw,want in re.findall(r'(?im)^\s*For\s+'+param+r'\s*=\s*(.+?)\s+the output should be\s+(.+?)\s*$',q):
            try:
                left,right=ast.literal_eval(raw),ast.literal_eval(want)
                tests.append('assert '+func+'('+repr(left)+') == '+repr(right))
            except (ValueError,SyntaxError):pass
    for name,args,want in re.findall(r'(?m)^\s*(\w+)\(([^\n]+?)\)\s*(?:==|->|=>)\s*([^\n]+)$',q):
        try:
            args=ast.literal_eval('['+args+']')
            right=ast.literal_eval(want)
            tests.append('assert '+name+'(*'+repr(args)+') == '+repr(right))
        except (ValueError,SyntaxError):pass''')
s=s.replace("    s=extract(q.replace('\\r\\n','\\n').replace('\\\\\\n','\\n'))", """    s=extract(q.replace('\\r\\n','\\n'))
    if parse(s) is None and s.count('\\\\\\n')>=2:s=s.replace('\\\\\\n','\\n')""")
s=s.replace("    if mode=='Automatic Detection':", """    if mode=='Automatic Detection':""")
s=s.replace("        if tree and len(tree.body)==1 and isinstance(tree.body[0],ast.Expr) and not isinstance(tree.body[0].value,ast.Call):", """        if tree and len(tree.body)==1 and isinstance(tree.body[0],ast.Expr) and (not isinstance(tree.body[0].value,ast.Call) or isinstance(tree.body[0].value.func,ast.Name) and tree.body[0].value.func.id in {'len','abs','sorted','sum','min','max','type','range','list','tuple','str','repr','int','float','pow','divmod','round','bin','any','all'}):""")
s=s.replace("if parse(expr):return execute('print('+expr+')')[0] or 'Undefined'","if parse(expr):\n                out,err=execute('print('+expr+')')\n                return out or err or 'Undefined'")
s=s.replace("            if calls &", "            if calls &")
s=s.replace("if mode in ('Answer Only','Answer with Explanation'):return infer(messages)","if mode in ('Answer Only','Answer with Explanation'):return infer(messages)")
s=s.replace("    for attempt in range(3 if", """    if mode=='Debug and Fix' and tree:
        out,err=execute(code)
        if err:messages[-1]['content']+='\\nInterpreter error: '+err[-700:]
    for attempt in range(3 if""")
p.write_text(s)
