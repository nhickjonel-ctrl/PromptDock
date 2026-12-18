import psutil, tkinter as tk,json
src=open('upgrade.py').read()
exec(src.split('u.SendMessageW(h,16')[0])
e=edit(h)
exec('def replace'+src.split('def replace')[1].split('p=w.POINT()')[0])
root=tk.Tk();root.withdraw()
records=[]
def record(test,ok):
 print(test,bool(ok),flush=True)
 records.append(dict(id='ui/'+test,topic=test,difficulty='Desktop',passed=bool(ok),ms=None))
 with open('results/desktop.jsonl','w') as f:
  for row in records:f.write(json.dumps(row)+'\n')
def keys(*ks):
 for k in ks:u.keybd_event(k,0,0,0)
 for k in ks[::-1]:u.keybd_event(k,0,2,0)
 time.sleep(.12)
def waitfor(fn,timeout=8):
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  if fn():return True
  time.sleep(.04)
 return False
def read_copy():
 for _ in range(30):
  try:return root.clipboard_get()
  except tk.TclError:time.sleep(.04)
 raise RuntimeError("Clipboard remained locked")
def run(q,expect):
 replace(q)
 assert draft(e)==q
 before=u.GetClipboardSequenceNumber()
 u.PostMessageW(e,256,13,0)
 if not waitfor(lambda: not draft(e) and u.GetClipboardSequenceNumber()!=before):return False
 return read_copy().replace('\r\n','\n')==expect
pos=w.POINT()
u.GetCursorPos(c.byref(pos))
try:
 if not u.IsWindowVisible(h):keys(17,18,32)
 keys(17,18,32)
 record('shortcut hide',not u.IsWindowVisible(h))
 keys(17,18,32)
 record('shortcut show',u.IsWindowVisible(h))
 before=rect(h)
 x,y=before[0]+55,before[1]+12
 u.SetCursorPos(x,y)
 assert u.WindowFromPoint(w.POINT(x,y))==e
 u.mouse_event(2,0,0,0,0);u.mouse_event(4,0,0,0,0)
 time.sleep(.2)
 assert u.GetForegroundWindow()==h
 replace('if True:')
 keys(16,13)
 record('Shift Enter',draft(e)=='if True:\r\n')
 record('indentation and clipboard',run('if True:\r\n    print("test")','test\n'))
 record('large clipboard',run('print("x"*42000)','x'*42000+'\n'))
 record('rapid sequential',all(run('print('+str(k)+')',str(k)+'\n') for k in range(12)))
 record('stable position',before==rect(h))
 replace('while True: pass')
 u.PostMessageW(e,256,13,0)
 time.sleep(.25)
 if u.GetForegroundWindow()==h:keys(17,190)
 time.sleep(.4)
 record('cancel and recover',run('print(456)','456\n'))
 pid=w.DWORD()
 u.GetWindowThreadProcessId(h,c.byref(pid))
 proc=psutil.Process(pid.value)
 workers=[child for child in proc.children() if child.name()=='python.exe' and any('solver.py' in a for a in child.cmdline())]
 if workers:
  workers[0].kill()
  record('worker crash restart',run('print("ok")','ok\n'))
 if u.OpenClipboard(0):
  try:
   replace('print(321)')
   u.PostMessageW(e,256,13,0)
   waitfor(lambda: not draft(e))
   time.sleep(2.3)
  finally:u.CloseClipboard()
  seq=u.GetClipboardSequenceNumber()
  keys(17,18,67)
  record('clipboard contention and recopy',waitfor(lambda:u.GetClipboardSequenceNumber()!=seq) and read_copy().strip()=='321')
 record('shell still present',u.IsWindowVisible(u.FindWindowW('Shell_TrayWnd',None)))
finally:
 u.SetCursorPos(pos.x,pos.y)
 replace(s)
 print('draft restored',draft(e)==s)


