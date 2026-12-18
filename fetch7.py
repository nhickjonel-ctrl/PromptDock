import concurrent.futures,subprocess,os,hashlib
from pathlib import Path
os.chdir(Path(os.environ['LOCALAPPDATA'])/'PromptDock/Local')
size=4683073536
block=32000000
url='https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf'
def fetch(i):
    f=Path('qpart'+str(i))
    end=min(size,i+block)
    for n in range(6):
        if f.exists() and f.stat().st_size==end-i:return
        subprocess.run(['curl.exe','-fsSL','--max-time','55','-r',f'{i}-{end-1}','-o',str(f),url+f'?part={i}-{n}'])
    if f.stat().st_size!=end-i:raise ValueError(i)
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    list(pool.map(fetch,range(0,size,block)))
sha=hashlib.sha256()
with open('coder7.gguf','wb') as out:
    for i in range(0,size,block):
        data=Path('qpart'+str(i)).read_bytes()
        sha.update(data)
        out.write(data)
print(sha.hexdigest())
if sha.hexdigest()=='509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c':
    for i in range(0,size,block):Path('qpart'+str(i)).unlink()
