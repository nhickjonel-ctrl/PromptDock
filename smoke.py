import ctypes as c,time
u=c.windll.user32
settings=u.FindWindowW(None,'PromptDock  /  Settings')
if settings:u.SendMessageW(settings,16,0,0)
time.sleep(.4)
exec(open('upgrade.py').read().split('p=w.POINT()')[0])
q='i = 1\r\nwhile i <= 10:\r\nprint(i)\r\ni += 1'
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
  print('output',code.splitlines()==list(map(str,range(1,11))))
 else: print('request failed')
finally:
 if draft(e) in ('',q):replace(s)
 print('draft restored',draft(e)==s)

