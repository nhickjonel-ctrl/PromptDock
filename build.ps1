$compiler="$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $compiler /nologo /target:winexe /optimize+ /win32icon:dock.ico /out:PromptDock.exe /r:System.Net.Http.dll /r:System.Web.Extensions.dll /r:System.Security.dll /platform:x64 /resource:solver.py,solver Desk.cs Offline.cs
if ($LASTEXITCODE) {throw 'Build failed'}
& $compiler /nologo /target:winexe /optimize+ /win32icon:dock.ico /out:PromptDockSetup.exe /resource:PromptDock.exe,app /r:Microsoft.CSharp.dll Setup.cs
if ($LASTEXITCODE) {throw 'Installer build failed'}



