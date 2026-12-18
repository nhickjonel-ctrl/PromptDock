using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Windows.Forms;
using System.Security.Cryptography;
using System.Threading.Tasks;

static class Bundle {
#if LITE
 const string Name="Lite", Size="0.5", Hash="1d9614638d18024d0fbb36575a15f1302a3adf044df10345688ec4f6e1c4ff32";
 const int Space=1;
#elif PRO
 const string Name="Pro", Size="7", Hash="509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c";
 const int Space=6;
#else
 const string Name="Standard", Size="1.5", Hash="cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046";
 const int Space=2;
#endif
 static string status="Extracting the runtime…";
#if EDITION
 const string Filename="qwen2.5-coder-"+Size+"b-instruct-q4_k_m.gguf";
 static void GetModel(string path,string model){
  string local=Path.Combine(Application.StartupPath,Filename);
  if(File.Exists(local)){
   status="Copying "+Size+"B model from the installer folder…";
   File.Copy(local,model);
  }else{
   string url="https://huggingface.co/Qwen/Qwen2.5-Coder-"+Size+"B-Instruct-GGUF/resolve/main/"+Filename+"?download=true";
   string curl=Path.Combine(Environment.SystemDirectory,"curl.exe");
   if(!File.Exists(curl))throw new IOException("Place "+Filename+" beside this installer and retry.");
   var info=new ProcessStartInfo(curl,"-q -fLsS --proto =https --retry 2 --connect-timeout 30 --speed-limit 1024 --speed-time 120 -o \""+model+"\" \""+url+"\""){UseShellExecute=false,CreateNoWindow=true};
   using(var p=Process.Start(info)){
    while(!p.WaitForExit(500)){
     long bytes=File.Exists(model)?new FileInfo(model).Length:0;
     status="Downloading "+Size+"B model • "+(bytes/1000000)+" MB received";
    }
    if(p.ExitCode!=0)throw new IOException("Model download failed. Check your connection or put "+Filename+" beside setup.");
   }
  }
  File.WriteAllText(Path.Combine(path,"Local","edition.txt"),Name);
 }
#endif
 static string Stage(string parent) {
  string path=Path.Combine(parent,"PromptDock-"+Guid.NewGuid().ToString("N"));
  Directory.CreateDirectory(path);
  return path;
 }
 static void Extract(string path) {
  using(var archive=ZipFile.OpenRead(Application.ExecutablePath))archive.ExtractToDirectory(path);
  string model=Path.Combine(path,"Local","coder.gguf");
#if EDITION
  GetModel(path,model);
#endif
  status="Checking the model and testing offline answers…";
  using(var sha=SHA256.Create())
  using(var stream=File.OpenRead(model))
   if(BitConverter.ToString(sha.ComputeHash(stream)).Replace("-","").ToLowerInvariant()!=Hash)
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
  string title="PromptDock "+Name+" • "+Size+"B";
  string prompt="Install for this Windows account? Allow "+Space+" GB free.";
#if EDITION
  prompt+="\n\nSetup replaces the current PromptDock edition and keeps settings. It uses "+Filename+" beside setup or downloads it from Hugging Face.";
#endif
  if(MessageBox.Show(prompt,title,MessageBoxButtons.OKCancel)!=DialogResult.OK)return false;
  if(new DriveInfo(Path.GetPathRoot(dir)).AvailableFreeSpace<Space*1000000000L)throw new IOException("Free "+Space+" GB and try again.");
  Exception failure=null;
  using(var f=new Form{Text="PromptDock Offline Setup",Width=430,Height=126,StartPosition=FormStartPosition.CenterScreen,ControlBox=false,FormBorderStyle=FormBorderStyle.FixedDialog}){
   f.Text=title;
   var label=new Label{Left=20,Top=15,AutoSize=true,Text=status};
   f.Controls.Add(label);
   f.Controls.Add(new ProgressBar{Left=20,Top=45,Width=375,Style=ProgressBarStyle.Marquee});
   f.Shown+=async delegate{try{await Task.Run(()=>Deploy(dir));}catch(Exception e){failure=e;}finally{f.Close();}};
   using(var timer=new Timer{Interval=400}){
    timer.Tick+=delegate{label.Text=status;};
    timer.Start();
    f.ShowDialog();
   }
  }
  if(failure!=null)throw failure;
  return true;
 }
}
