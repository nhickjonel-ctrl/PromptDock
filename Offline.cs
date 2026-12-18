using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Threading.Tasks;
using System.Runtime.InteropServices;
using System.Windows.Forms;
public partial class Desk {
 static readonly string[] Modes={"Automatic Detection","Output Only","Answer Only","Full Python Code","Answer with Explanation","Debug and Fix","General Assistant"};
 Process worker;
 IntPtr job;
 Timer release=new Timer{Interval=90000};
 [DllImport("kernel32.dll")]static extern IntPtr CreateJobObject(IntPtr a,string name);
 [DllImport("kernel32.dll")]static extern bool SetInformationJobObject(IntPtr job,int kind,IntPtr data,int length);
 [DllImport("kernel32.dll")]static extern bool AssignProcessToJobObject(IntPtr job,IntPtr proc);
 [DllImport("kernel32.dll")]static extern bool CloseHandle(IntPtr h);
 void StopWorker(){
 release.Stop();
 if(job!=IntPtr.Zero){CloseHandle(job);job=IntPtr.Zero;}
 if(worker!=null){try{if(!worker.HasExited)worker.Kill();}catch{}worker.Dispose();worker=null;}
 }
 void Launch(){
 StopWorker();
 var root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","Python");
 string exe=Path.Combine(Application.StartupPath,"Engine","Python","python.exe");
 if(!File.Exists(exe))exe=Path.Combine(root,"Python314","python.exe");
 if(!File.Exists(exe))throw new ApplicationException("Install Python 3.14 and run InstallLocal.ps1.");
 Directory.CreateDirectory(folder);
 var script=Path.Combine(folder,"solver.py");
 using(var s=typeof(Desk).Assembly.GetManifestResourceStream("solver"))
 using(var f=File.Create(script))s.CopyTo(f);
 job=CreateJobObject(IntPtr.Zero,null);
 var flags=new byte[144];flags[17]=32;
 var data=Marshal.AllocHGlobal(flags.Length);
 try{
 Marshal.Copy(flags,0,data,flags.Length);
 if(!SetInformationJobObject(job,9,data,flags.Length))throw new ApplicationException("Cannot create worker job.");
 }finally{Marshal.FreeHGlobal(data);}
 worker=Process.Start(new ProcessStartInfo(exe,"-I -X utf8 -u \""+script+"\""){UseShellExecute=false,CreateNoWindow=true,WorkingDirectory=folder,RedirectStandardInput=true,RedirectStandardOutput=true,RedirectStandardError=true,StandardOutputEncoding=Encoding.UTF8});
 if(!AssignProcessToJobObject(job,worker.Handle)){StopWorker();throw new ApplicationException("Worker isolation failed.");}
 worker.BeginErrorReadLine();
 }
 class Result {public bool low {get;set;}public string text {get;set;}public string error {get;set;}}
 bool solving,cancelled;
 void CancelRequest(){if(solving){cancelled=true;StopWorker();}}
 async Task<string> Solve(string prompt,string mode,bool test=false){
 if(solving)throw new ApplicationException("Request in progress.");
 cancelled=false;solving=true;release.Stop();
 try{
 var bytes=Encoding.UTF8.GetBytes(Json().Serialize(new{prompt,mode,speed=opt.Speed,timeout=opt.Timeout,history=test?null:memory})+"\n");
 for(int i=0;i<2;i++){
 try{
 if(worker==null||worker.HasExited)Launch();
 var read=worker.StandardOutput.ReadLineAsync();
 await worker.StandardInput.BaseStream.WriteAsync(bytes,0,bytes.Length);
 await worker.StandardInput.BaseStream.FlushAsync();
 if(await Task.WhenAny(read,Task.Delay(300000))!=read){StopWorker();throw new TaskCanceledException();}
 var line=await read;
 if(line==null)throw new IOException();
 var reply=Json().Deserialize<Result>(line);
 release.Interval=reply.low?5000:90000;
 if(reply.error!=null)throw new ApplicationException(reply.error);
 if(String.IsNullOrEmpty(reply.text))throw new ApplicationException("Empty result.");
 return reply.text;
 }catch(IOException){StopWorker();if(closing||cancelled)break;}
 }
 throw new ApplicationException("Worker failed. Check Python and Wasmtime.");
 }finally{solving=false;if(!closing)release.Start();}
 }
}
