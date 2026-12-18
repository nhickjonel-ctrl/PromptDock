from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import os, sys, hashlib, shutil, subprocess, base64

local=Path(os.environ['LOCALAPPDATA'])/'PromptDock'/'Local'
py=Path(sys.base_prefix)
site=py/'Lib/site-packages'
build=Path('dist')
editions='--editions' in sys.argv
installer=build/('common.exe' if editions else 'PromptDock-Offline-x64.exe')
shutil.copyfile(build/'stub.exe',installer)
def add(file,name):
    if '__pycache__' in file.parts or file.suffix in {'.pyc','.pyo'}:return
    z.write(file,name,ZIP_STORED if file.suffix=='.gguf' else ZIP_DEFLATED)

with ZipFile(installer,'a',ZIP_DEFLATED,compresslevel=3) as z:
    z.writestr('PromptDock.engine','PromptDock Qwen2.5-Coder-Instruct Q4_K_M, llama.cpp b6500')
    for name in ['LICENSE-Qwen','LICENSE-llama.cpp']:
        add(build/name,name)
    for name in ['python.exe','python3.dll','python314.dll','LICENSE.txt','vcruntime140.dll','vcruntime140_1.dll']:
        add(py/name,'Python/'+name)
    for folder in ['Lib','DLLs']:
        for file in (py/folder).rglob('*'):
            if file.is_file() and not set(file.relative_to(py).parts)&{'site-packages','test','tests','idlelib','ensurepip','tkinter','turtledemo'}:
                add(file,'Python/'+file.relative_to(py).as_posix())
    for package in 'wasmtime black click mypy_extensions packaging pathspec platformdirs pytokens'.split():
        for entry in distribution(package).files:
            file=Path(entry.locate()).resolve()
            if not file.is_relative_to(site) or file.suffix=='.pyc':continue
            record=entry.hash
            if record and record.mode=='sha256':
                assert base64.urlsafe_b64encode(hashlib.sha256(file.read_bytes()).digest()).decode().rstrip('=')==record.value,file
            add(file,'Python/'+file.relative_to(py).as_posix())
    for name in ['vcruntime140','vcruntime140_1','msvcp140','msvcp140_codecvt_ids']:
        add(Path(os.environ['SystemRoot'])/'System32'/(name+'.dll'),'Local/bin/'+name+'.dll')
    for name,folder,checksum in [
        ('runtime.zip','bin','73e00267e852e666a6fce2c3fb7a2603dd1934a37259f3f45c2c1b6983fa605a'),
        ('py.zip','wasi','b8a63559c56760bbdc310dedb74fd69d10bcbafae26b705bea0ad353ad256888')]:
        assert hashlib.sha256((local/name).read_bytes()).hexdigest()==checksum
        with ZipFile(local/name) as archive:
            for f in archive.namelist():
                if f.endswith('.exe') and f!='llama-server.exe':continue
                z.writestr('Local/'+folder+'/'+f,archive.read(f))
    subprocess.run([sys.executable,'-I','knowledge.py'],env=dict(os.environ,LOCALAPPDATA=str(build.resolve())),check=True)
    add(build/'PromptDock/knowledge.sqlite','knowledge.sqlite')
    add(Path('solver.py'),'solver.py')
    add(Path('verify_engine.py'),'verify.py')
    if not editions:add(local/'coder.gguf','Local/coder.gguf')
print(installer,installer.stat().st_size)
if editions:
    vk=local/'vk.zip'
    assert hashlib.sha256(vk.read_bytes()).hexdigest()=='d485ce9cdda9967d2b27a054bb7e16b57a56a332a4b54b2f02964b95ee591548'
    for edition in ['Lite','Standard','Pro']:
        out=build/('PromptDock-'+edition+'-x64.exe')
        shutil.copyfile(build/(edition+'.stub.exe'),out)
        with ZipFile(installer) as src, ZipFile(out,'a',ZIP_DEFLATED,compresslevel=2) as z:
            for name in src.namelist():
                z.writestr(name,src.read(name))
                if edition!='Lite' and name.startswith(('Local/bin/msvcp140','Local/bin/vcruntime140')):
                    z.writestr(name.replace('/bin/','/vk/'),src.read(name))
            if edition!='Lite':
                with ZipFile(vk) as archive:
                    for f in archive.namelist():
                        if f.endswith('.exe') and f!='llama-server.exe':continue
                        z.writestr('Local/vk/'+f,archive.read(f))
        print(out,out.stat().st_size,flush=True)
