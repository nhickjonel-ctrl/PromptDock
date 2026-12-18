from pathlib import Path
import gzip,json,random,time,ast,re,solver,sys
cases=[json.loads(l) for l in gzip.open('HumanEval.jsonl.gz')]
ids=random.Random(9101).sample(range(164),40)
items=[]
for i in ids:
    c=cases[i]
    items.append(('HumanEval/'+str(i),'Full Python Code','Complete the function including its signature and imports.\n'+c['prompt'],c['test']+'\ncheck('+c['entry_point']+')\nprint("PASS")'))
for i,(q,options,correct) in enumerate([
('Which is immutable?','list tuple dict set',1),('Which keyword creates a generator value?','pass def yield try',2),('Which type has unique elements?','set list tuple str',0),('Which protocol supports with statements?','iterator descriptor context-manager callable',2),('Which operation has logarithmic search time in a sorted array?','scan binary-search sort map',1),('Which function pairs sequences?','range filter zip abs',2),('Which is a Python boolean literal?','TRUE true true() True',3),('Which exception does 1/0 raise?','ValueError ZeroDivisionError KeyError IndexError',1),('Which decorator defines an alternate constructor receiving cls?','classmethod property staticmethod override',0),('What does 2**3**2 evaluate to?','64 512 256 32',1)]):
    items.append(('MCQ/'+str(i),'Automatic Detection',q+'\n'+'\n'.join(chr(65+j)+'. '+s for j,s in enumerate(options.split())),chr(65+correct)))
for i,(q,assertion) in enumerate([
('def add(a,b): return a-b','add(4,2)==6 and add(-1,0)==-1'),
('def square(n): return n^2','square(4)==16 and square(-3)==9'),
('def is_even(n): return n%2==1','is_even(2) and not is_even(3)'),
('def factorial(n): return n*factorial(n-1)','factorial(5)==120 and factorial(0)==1'),
('def reverse(s): return s[::1]','reverse("abc")=="cba"'),
('def maximum(a):\n m=0\n for x in a:m=max(x,m)\n return m','maximum([-5,-2])==-2'),
('def total(a):\n return sum(a[:-1])','total([1,2,3])==6'),
('def count_vowels(s): return sum(x in "aeiou" for x in s)\n# handle uppercase','count_vowels("ABCae")==3'),
('def palindrome(s)\n return s=s[::-1]','palindrome("aba") and not palindrome("ab")'),
('def first(a): return a[1]','first([4,5])==4')]):
    items.append(('Debug/'+str(i),'Debug and Fix','Fix this function and retain its name and parameters.\n'+q,'assert '+assertion+'\nprint("PASS")'))
if __name__=='__main__':
    path=Path(sys.argv[1] if len(sys.argv)>1 else 'results/model.jsonl')
    if path.stem=='recheck':
        failed={r['id'] for r in map(json.loads,Path('results/regression.jsonl').open()) if not r['passed']}
        items=[t for t in items if t[0] in failed]
    done={json.loads(l)['id'] for l in path.open()} if path.exists() else set()
    try:
        with path.open('a') as f:
            for num,(key,mode,q,check) in enumerate(items):
                if key in done:continue
                start=time.perf_counter()
                result=error=''
                passed=False
                try:
                    result=solver.solve(dict(prompt=q,mode=mode))
                    if key.startswith('MCQ'):passed=bool(re.match('^'+check+r'\b',result.strip()))
                    else:
                        out,error=solver.execute(result+'\n'+check)
                        passed=not error and out.strip().endswith('PASS')
                except Exception as e:error=str(e)
                item=dict(id=key,topic=key.split('/')[0],difficulty='Model evaluation',passed=passed,ms=round(1000*(time.perf_counter()-start),2),engine=solver.loaded,answer=result)
                if not passed:item.update(question=q,expected=check,actual=result,error=error)
                f.write(json.dumps(item)+'\n');f.flush()
                print(key,passed,round(item['ms']),error[-80:],flush=True)
    finally:solver.stop_model()
