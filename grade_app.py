import ctypes as c,time
u=c.windll.user32
settings=u.FindWindowW(None,'PromptDock  /  Settings')
if settings:u.SendMessageW(settings,16,0,0)
time.sleep(.4)
exec(open('upgrade.py').read().split('p=w.POINT()')[0])
from grade_test import problem as q
try:
 replace(q)
 assert draft(e)==q
 x,y,_,_=rect(h)
 btn=u.WindowFromPoint(w.POINT(x+142,y+13))
 assert u.GetAncestor(btn,2)==h and draft(btn)=='Py'
 seq=u.GetClipboardSequenceNumber()
 u.PostMessageW(btn,245,0,0)
 for i in range(90):
  time.sleep(.5)
  if not draft(e) and seq!=u.GetClipboardSequenceNumber():break
 if not draft(e) and seq!=u.GetClipboardSequenceNumber():
  import tkinter as tk
  t=tk.Tk();t.withdraw()
  code=t.clipboard_get()
  import ast
  tree=ast.parse(code)
  import solver
  for data,key in [('80 10 90 20 70 30 95 40','85.00'),('80 10 90 20 70 30 95 20','Error')]:
   out,err=solver.execute("import sys,io\nsys.stdin=io.StringIO("+repr(data.replace(' ','\n'))+")\n"+code)
   print(key in out,out[-70:],err[:90])
  assert solver.solve(dict(prompt='What is the output?\nprint(2+3)\nA. 3\nB. 5'))=='B. 5'
  print(code[:2400])
 else: print('request failed')
finally:
 if draft(e) in ('',q):replace(s)
 print('draft restored',draft(e)==s)


