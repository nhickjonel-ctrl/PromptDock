using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
using Microsoft.Win32;
class Setup {
 [STAThread] static int Main(string[] args){
 string dir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","PromptDock");
 string app=Path.Combine(dir,"PromptDock.exe"),setup=Path.Combine(dir,"Setup.exe");
 string shortcut=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs),"PromptDock.lnk");
 const string uninstall=@"Software\Microsoft\Windows\CurrentVersion\Uninstall\PromptDock";
 try{
#if FULL
 if(args.Length==1 && args[0]=="/verify")return Bundle.Verify();
#endif
 foreach(var p in Process.GetProcessesByName("PromptDock"))if(p.SessionId==Process.GetCurrentProcess().SessionId){MessageBox.Show("Exit PromptDock from the tray first.");return 1;}
 if(args.Length>0&&args[0]=="/remove"){
 if(MessageBox.Show("Remove PromptDock, its bundled engine and saved settings?","PromptDock",MessageBoxButtons.YesNo)!=DialogResult.Yes)return 1;
 string engine=Path.Combine(dir,"Engine");
 if(File.Exists(Path.Combine(engine,"PromptDock.engine")))Directory.Delete(engine,true);
 using(var k=Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Run"))k.DeleteValue("PromptDock",false);
 Registry.CurrentUser.DeleteSubKeyTree(uninstall,false);
 File.Delete(shortcut);File.Delete(app);
 string cfg=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"PromptDock","settings.json");
 File.Delete(Path.Combine(Path.GetDirectoryName(cfg),"solver.py"));File.Delete(Path.Combine(Path.GetDirectoryName(cfg),"knowledge.sqlite"));File.Delete(cfg);File.Delete(cfg+".tmp");
 var info=new ProcessStartInfo("powershell.exe","-NoProfile -NonInteractive -Command \"Wait-Process -Id "+Process.GetCurrentProcess().Id+" -ErrorAction SilentlyContinue; Remove-Item -LiteralPath (Join-Path $env:LOCALAPPDATA 'Programs\\PromptDock\\Setup.exe')\""){UseShellExecute=false,CreateNoWindow=true,WindowStyle=ProcessWindowStyle.Hidden};Process.Start(info);return 0;}
#if FULL
 if(!Bundle.Install(dir))return 1;
#endif
 Directory.CreateDirectory(dir);
 using(var s=typeof(Setup).Assembly.GetManifestResourceStream("app"))using(var f=File.Create(app))s.CopyTo(f);
#if FULL
 using(var s=typeof(Setup).Assembly.GetManifestResourceStream("uninstaller"))using(var f=File.Create(setup))s.CopyTo(f);
#else
 if(!String.Equals(Application.ExecutablePath,setup,StringComparison.OrdinalIgnoreCase))File.Copy(Application.ExecutablePath,setup,true);
#endif
 dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
 dynamic link=shell.CreateShortcut(shortcut);link.TargetPath=app;link.Arguments="--show";link.Save();
 using(var k=Registry.CurrentUser.CreateSubKey(uninstall)){k.SetValue("DisplayName","PromptDock");k.SetValue("DisplayIcon",app);k.SetValue("UninstallString","\""+setup+"\" /remove");}
 Process.Start(app,"--show");return 0;
 }catch(Exception e){MessageBox.Show(e.Message,"PromptDock Setup");return 1;}}
}
