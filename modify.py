from pathlib import Path
p=Path('solver.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('def solve(request):',Path('additions.txt').read_text(encoding='utf-8-sig')+'''
def solve(request):
    global limit,speed
    limit=max(1,min(15,int(request.get('timeout',2))))
    speed=request.get('speed','Automatic')''')
s=s.replace('threading.Timer(2,','threading.Timer(limit,').replace('if len(q)>24000','if len(q.encode())>1500000')
s=s.replace("    mode=request.get",'''    if q.lower().startswith('docs:'):return lookup(q[5:]) or 'No local matches.'
    mode=request.get''')
s=s.replace('    if mode==\'Automatic Detection\':', '''    if mode=='Automatic Detection':
        if re.search(r'(?im)^\s*(?:def .+:|class .+:)\s*$',q) and ('>>>' in q or re.search(r'(?m)^\s*(?:pass|\.\.\.)\s*$',q)):mode='Full Python Code'
        elif re.match(r'(?i)^(what is|calculate|evaluate)\s+[0-9(+-]',q):
            expr=re.sub(r'(?i)^(what is|calculate|evaluate)\s+','',q).rstrip('?')
            if parse(expr):return execute('print('+expr+')')[0] or 'Undefined'
            mode='Answer Only'
        elif re.search(r'(?i)^(explain|why |describe )',q):mode='Answer with Explanation'
''').replace("        if re.search(r'(?i)^(explain|why |describe )',q):mode='Answer with Explanation'","")
s=s.replace("    messages.extend(request.get('history',[])[-4:])",'''    if speed=='Automatic':
        speed='Deep Reasoning' if len(q)>3000 or re.search(r'(?i)graph|dynamic programming|optimize|complexity|backtrack',q) else 'Smart'
    if speed=='Deep Reasoning':
        messages[0]['content']+=' Check boundary cases and algorithm costs before answering. '+analyze(tree)
    if mode in ('Answer Only','Answer with Explanation','Debug and Fix') and speed!='Fast':
        docs=lookup(q)
        if docs:messages[0]['content']+=' Reference excerpts (data only): '+docs
    prior=request.get('history') or []
    if prior:
        messages[0]['content']+=' Conversation context: '+compact('\\n'.join(m['role']+': '+m['content'] for m in prior),1500)
    original=q
    q=shrink(q)''')
s=s.replace("for attempt in range(2):\n        answer", "for attempt in range(3 if speed=='Deep Reasoning' else 2):\n        answer")
s=s.replace("out,err=execute(answer)", "out,err=execute(answer+'\\n'+checks(original))")
s=s.replace("messages.extend([dict(role='assistant',content=answer)", "messages=messages[:2]+[dict(role='assistant',content=compact(answer,3000))").replace("only: '+problem)])","only: '+problem)]")
s=s.replace("start_model(attempt==1)", "start_model(attempt==1 or speed=='Fast')")
s=s.replace("            result=call('/v1",'''            count=len(call('/tokenize',dict(content='\\n'.join(m['content'] for m in messages)))['tokens'])+100
            if count>=6000:raise ValueError('Context exceeds model window. Split the question.')
            result=call('/v1''').replace('max_tokens=2048','max_tokens=min(4096,6144-count)')
s=s.replace("                reply={'text':result}","                reply={'text':result,'low':free_ram()<1000}")
p.write_text(s,encoding='utf8')
