import ctypes as c
from ctypes import wintypes as w
from PIL import ImageGrab
u=c.windll.user32
u.SetProcessDPIAware()
h=u.FindWindowW(None,'PromptDock')
r=w.RECT()
u.GetWindowRect(h,c.byref(r))
print(h,u.IsWindowVisible(h),r.left,r.top,r.right,r.bottom)
if h and u.IsWindowVisible(h):ImageGrab.grab((r.left,r.top,r.right,r.bottom)).save('preview.png')
