using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Windows.Forms;
using System.Security.Cryptography;
using System.Threading.Tasks;

static class Bundle {
 static string Stage(string parent) {
  string path=Path.Combine(parent,"PromptDock-"+Guid.NewGuid().ToString("N"));
  Directory.CreateDirectory(path);
  return path;
 }
 static void Extract(string path) {
  using(var archive=ZipFile.OpenRead(Application.ExecutablePath))archive.ExtractToDirectory(path);
  string model=Path.Combine(path,"Local","coder.gguf");
  using(var sha=SHA256.Create())
  using(var stream=File.OpenRead(model))
   if(BitConverter.ToString(sha.ComputeHash(stream)).Replace("-","").ToLowerInvariant()!="cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046")
    throw new InvalidDataException("Model integrity check failed.");
  var info=new ProcessStartInfo(Path.Combine(path,"Python","python.exe"),"-I -B -X utf8 verify.py"){
   WorkingDirectory=path,UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true
  };
  using(var p=Process.Start(info)){
   var errors=p.StandardError.ReadToEndAsync();
   if(!p.WaitForExit(180000)){p.Kill();throw new Exception("Engine test timed out.");}
   if(p.ExitCode!=0)throw new Exception("Engine test failed. "+errors.Result);
  }
 }
 public static int Verify(){
  string path=Stage(Path.GetTempPath());
  try{Extract(path);return 0;}
  catch(Exception e){Console.Error.WriteLine(e);return 1;}
  finally{Directory.Delete(path,true);}
 }
 static void Deploy(string dir){
  string target=Path.Combine(dir,"Engine");
  if(Directory.Exists(target)&&!File.Exists(Path.Combine(target,"PromptDock.engine")))
   throw new IOException("An unrelated Engine folder exists in "+dir);
  string stage=Stage(dir),old=stage+".previous";
  try{
   Extract(stage);
   if(Directory.Exists(target))Directory.Move(target,old);
   try{Directory.Move(stage,target);}
   catch{if(Directory.Exists(old))Directory.Move(old,target);throw;}
   if(Directory.Exists(old))Directory.Delete(old,true);
  }finally{if(Directory.Exists(stage))Directory.Delete(stage,true);}
 }
 public static bool Install(string dir){
  if(MessageBox.Show("Install PromptDock and its offline CPU model for this Windows account? Allow 2 GB free. Setup will launch PromptDock when ready.","PromptDock Offline Setup",MessageBoxButtons.OKCancel)!=DialogResult.OK)return false;
  if(new DriveInfo(Path.GetPathRoot(dir)).AvailableFreeSpace<2000000000L)throw new IOException("Free 2 GB and try again.");
  Exception failure=null;
  using(var f=new Form{Text="PromptDock Offline Setup",Width=430,Height=126,StartPosition=FormStartPosition.CenterScreen,ControlBox=false,FormBorderStyle=FormBorderStyle.FixedDialog}){
   f.Controls.Add(new Label{Left=20,Top=15,AutoSize=true,Text="Extracting files and testing the offline engine…"});
   f.Controls.Add(new ProgressBar{Left=20,Top=45,Width=375,Style=ProgressBarStyle.Marquee});
   f.Shown+=async delegate{try{await Task.Run(()=>Deploy(dir));}catch(Exception e){failure=e;}finally{f.Close();}};
   f.ShowDialog();
  }
  if(failure!=null)throw failure;
  return true;
 }
}
