import runpy, pathlib, black
base=pathlib.Path.cwd()
s=runpy.run_path(str(base/'solver.py'))
assert s['ROOT']==base/'Local'
assert black.format_str('a=1',mode=black.Mode()).strip()=='a = 1'
assert s['lookup']('heapq')
output=s['solve']({'prompt':'print(6*7)','timeout':15})
assert output=='42\n',repr(output)
try:
    assert s['solve']({'prompt':'ask: Reply only with the word hello.', 'speed':'Fast'}).strip()
finally:
    s['stop_model']()
