import ctypes as c,os,time,subprocess,shutil
from ctypes import wintypes as w
u=c.windll.user32
u.SetProcessDPIAware()
def edit(h):
 items=[]
 def add(a,d):
  b=c.create_unicode_buffer(256)
  u.GetClassNameW(a,b,256)
  if '.EDIT.' in b.value:items.append(a)
  return 1
 u.EnumChildWindows(h,c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)(add),0)
 return items[0]
def draft(e):
 n=u.SendMessageW(e,14,0,0)
 b=c.create_unicode_buffer(n+1)
 u.SendMessageW(e,13,n+1,b)
 return b.value
def rect(h):
 r=w.RECT()
 u.GetWindowRect(h,c.byref(r))
 return r.left,r.top,r.right,r.bottom
h=u.FindWindowW(None,'PromptDock')
s=draft(edit(h))
u.SendMessageW(h,16,0,0)
time.sleep(.6)
path=os.path.join(os.environ['LOCALAPPDATA'],'Programs','PromptDock')
app=os.path.join(path,'PromptDock.exe')
shutil.copyfile('PromptDock.exe',app)
shutil.copyfile('PromptDockSetup.exe',os.path.join(path,'Setup.exe'))
subprocess.Popen([app,'--show'])
time.sleep(1)
h=u.FindWindowW(None,'PromptDock')
e=edit(h)
def replace(t):
 u.SendMessageW(e,177,0,-1)
 u.SendMessageW(e,194,0,t)
p=w.POINT()
u.GetCursorPos(c.byref(p))
try:
 before=rect(h)
 x,y=before[0]+55,before[1]+13
 u.SetCursorPos(x,y)
 time.sleep(.45)
 print('target',u.WindowFromPoint(w.POINT(x,y)),e)
 assert u.WindowFromPoint(w.POINT(x,y))==e
 u.mouse_event(2,0,0,0,0);u.mouse_event(4,0,0,0,0)
 time.sleep(.2)
 assert u.GetForegroundWindow()==h
 u.keybd_event(65,0,0,0);u.keybd_event(65,0,2,0)
 time.sleep(.2)
 print('typed',draft(e).lower()=='a')
 sample=('long prompt '*40+'\r\n')*10+'last line'
 replace(sample)
 time.sleep(.4)
 print(before,rect(h),len(draft(e)),len(sample),draft(e)==sample)
finally:
 u.SetCursorPos(p.x,p.y)
 replace(s)
 assert draft(e)==s
 print('draft restored',rect(h))
