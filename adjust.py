from pathlib import Path
p=Path('solver.py')
s=p.read_text().replace('(?:==|->|=>)','(?:==>|==|->|=>)')
s=s.replace('    if mode==\'Automatic Detection\':','''    if mode=='Automatic Detection':''')
s=s.replace("    raw=bool(tree",'''    if mode=='Automatic Detection' and re.match(r'(?i)^(?:true or false|true/false)[: ]',q):
        expr=q.split(':',1)[-1].strip().rstrip('?')
        if ':' in q and parse(expr):
            out,err=execute('print(bool('+expr+'))')
            if not err:return out.strip()
    raw=bool(tree''')
s=s.replace("    if mode=='Output Only' or", """    if mode=='Answer Only' and not raw:
        options=re.findall(r'(?m)^\\s*([A-D])[.)]\\s*(.+)$',q)
        if options:
            snippet=source(re.split(r'(?m)^\\s*[A-D][.)]\\s*',q)[0])
            st=parse(snippet)
            if st and st.body:
                if len(st.body)==1 and isinstance(st.body[0],ast.Expr) and not snippet.startswith('print('):
                    snippet='print('+snippet+')'
                out,err=execute(snippet)
                matching=[k+'. '+v for k,v in options if v.strip()==out.strip()]
                if not err and len(matching)==1:return matching[0]
    if mode=='Output Only' or""")
s=s.replace("q=request['prompt'].strip('\\r\\n')", """q=request['prompt'].strip('\\r\\n')
    if not q.strip():raise ValueError('Empty question.')""")
s=s.replace("        out,err=execute(code)\n        if '\\0'", """        out,err=execute(code)
        if '\\0'""")
s=s.replace("    for attempt in range(3 if speed=='Deep Reasoning' else 2):", """    visible=checks(original)
    if visible:
        messages[0]['content']+=' Verify that your function satisfies these provided examples: '+compact(visible,900)
    for attempt in range(3 if speed=='Deep Reasoning' or visible else 2):""").replace("execute(answer+'\\n'+checks(original))","execute(answer+'\\n'+visible)")
s=s.replace('        except (OSError,RuntimeError,http.client.HTTPException):','        except (OSError,RuntimeError,http.client.HTTPException,ConnectionError):')
s=s.replace("    if mode in ('Answer Only','Answer with Explanation'):return infer(messages)", """    if mode in ('Answer Only','Answer with Explanation'):
        return infer(messages)""")
p.write_text(s)
