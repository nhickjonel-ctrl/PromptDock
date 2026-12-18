import ctypes as c
from ctypes import wintypes as w
u=c.windll.user32
u.SetProcessDPIAware()
h=u.FindWindowW(None,'PromptDock')
print(h,u.IsWindowVisible(h))
for x in [1455,1500,1580,1610]:
 a=u.WindowFromPoint(w.POINT(x,1055))
 b=c.create_unicode_buffer(256)
 u.GetClassNameW(a,b,256)
 print(x,a,b.value,u.GetAncestor(a,2))
