"""Run a small, reproducible comparison with local weights. No desktop interaction."""
import json, statistics, tempfile, shutil, time
from pathlib import Path
import solver

cases = [
    ('What is the capital of Japan? Answer with the city only.', 'tokyo'),
    ('Which planet is called the Red Planet? Answer with its name only.', 'mars'),
    ('Which element has chemical symbol Fe? One word.', 'iron'),
    ('What is the largest ocean on Earth? Give only its full English name.', 'pacific ocean'),
    ('Reply only with the number of minutes in two and a half hours.', '150'),
    ('A shirt costs 800 pesos before a 15 percent discount. Give only the final price as digits.', '680'),
    ('If yesterday was Monday, what day is the day after tomorrow? One word.', 'thursday'),
    ('How many r letters are in strawberry? Respond with a single digit.', '3'),
    ('What does print(17 // 5) output in Python? Output only.', '3'),
    ('What does print("python"[1:5:2]) output? Output only.', 'yh'),
    ('What is the output of print(len(set([2, 2, 3, 1])))? Give only the number.', '3'),
    ('What does print(sum(range(2, 10, 3))) output? Answer with digits only.', '15'),
]
def compare():
    original=solver.ROOT
    rows=[]
    for name,model in [('Lite',next(Path('dist').glob('*0.5b*.gguf'))),('Standard',original/'coder.gguf'),('Pro',original/'coder7.gguf')]:
        with tempfile.TemporaryDirectory(dir='dist') as folder:
            root=Path(folder).resolve()
            (root/'coder.gguf').hardlink_to(model.resolve())
            (root/'edition.txt').write_text(name)
            shutil.copytree(original/'bin',root/'bin')
            solver.ROOT=root
            try:
                for gpu in ([False] if name=='Lite' else [False,True]):
                    if gpu:shutil.copytree(original/'vk',root/'vk')
                    begin=time.monotonic()
                    solver.solve({'prompt':'ask: Reply with just hello.'})
                    warm=time.monotonic()-begin
                    answers=[]
                    for q,expected in cases:
                        start=time.monotonic()
                        answer=solver.solve({'prompt':'ask: '+q})
                        elapsed=time.monotonic()-start
                        answers.append(dict(question=q,expected=expected,answer=answer,correct=answer.lower().strip().rstrip('.')==expected,seconds=round(elapsed,3)))
                    row=dict(edition=name,engine=solver.loaded,warmup_seconds=round(warm,2),median_seconds=statistics.median(a['seconds'] for a in answers),correct=sum(a['correct'] for a in answers))
                    print(row,flush=True)
                    rows.append(dict(**row,answers=answers))
                    Path('results/desktop_models.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
                    solver.stop_model()
            finally:
                solver.stop_model()
                solver.ROOT=original
if __name__=='__main__':compare()
