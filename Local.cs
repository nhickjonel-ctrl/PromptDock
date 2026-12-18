using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.Text.RegularExpressions;
public partial class Desk {
 const string LocalModel="Qwen2.5 Coder 1.5B";
 static string home=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"PromptDock","Local");
 static bool Installed(){return File.Exists(Path.Combine(home,"coder.gguf"))&&File.Exists(Path.Combine(home,"bin","llama-cli.exe"));}
 static async Task<string> LocalReply(List<object> messages){
 if(!Installed())throw new ApplicationException("Run InstallLocal.ps1 to install local mode.");
 var prompt=new StringBuilder();
 foreach(var obj in messages){
 var m=Json().Deserialize<Dictionary<string,string>>(Json().Serialize(obj));
 string role=m["role"]=="developer"?"system":m["role"];
 prompt.Append("<|im_start|>"+role+"\n"+m["content"].Replace("<|im_","< |im_")+"<|im_end|>\n");
 }
 prompt.Append("<|im_start|>assistant\n");
 string temp=Path.Combine(home,Guid.NewGuid().ToString("N")+".txt");
 try{
 File.WriteAllText(temp,prompt.ToString(),new UTF8Encoding(false));
 var info=new ProcessStartInfo(Path.Combine(home,"bin","llama-cli.exe"),"-m coder.gguf -f "+Path.GetFileName(temp)+" --no-display-prompt --no-escape -no-cnv --temp 0 --no-context-shift -c 8192 -n 4096 -t 4"){
 WorkingDirectory=home,UseShellExecute=false,CreateNoWindow=true,RedirectStandardOutput=true,RedirectStandardError=true,StandardOutputEncoding=Encoding.UTF8};
 using(var p=Process.Start(info)){
 active=p;
 var output=p.StandardOutput.ReadToEndAsync();var err=p.StandardError.ReadToEndAsync();
 if(!await Task.Run(()=>p.WaitForExit(300000))){p.Kill();throw new TaskCanceledException();}
 var text=(await output).TrimEnd();await err;
 const string end="[end of text]";
 if(p.ExitCode!=0||!text.EndsWith(end))throw new ApplicationException("Incomplete local answer. Shorten the prompt or clear history.");
 return text.Substring(0,text.Length-end.Length).TrimEnd();
 }
 }finally{active=null;File.Delete(temp);}
 }
 static async Task<string> PythonCode(string text){
 text=text.Replace("\r\n","\n").Replace("\r","\n");
 var blocks=Regex.Matches(text,@"(?im)^[ \t]*(?:```|~~~)[ \t]*(?:python3?|py)?[ \t]*\n([\s\S]*?)^[ \t]*(?:```|~~~)[ \t]*$");
 if(blocks.Count>0){var b=new StringBuilder();foreach(Match block in blocks)b.AppendLine(block.Groups[1].Value);text=b.ToString();}
 else text=Regex.Replace(text,@"(?im)^[ \t]*`{2,}[ \t]*(?:python3?|py)?[ \t]*$","");
 if(String.IsNullOrWhiteSpace(text))throw new ApplicationException("No Python code returned.");
 string root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","Python");
 string exe=null;
 if(Directory.Exists(root))foreach(var d in Directory.GetDirectories(root,"Python3*"))if(File.Exists(Path.Combine(d,"python.exe")))exe=Path.Combine(d,"python.exe");
 if(exe==null)throw new ApplicationException("Install per-user Python 3 for code formatting.");
 string script="import sys,textwrap,importlib.util; s=textwrap.dedent(sys.stdin.read()).strip(); compile(s,'<answer>','exec'); s=__import__('black').format_str(s,mode=__import__('black').Mode()) if importlib.util.find_spec('black') else s; compile(s,'<answer>','exec'); sys.stdout.write(s)";
 var info=new ProcessStartInfo(exe,"-I -X utf8 -c \""+script+"\""){UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true,RedirectStandardOutput=true,RedirectStandardError=true,StandardOutputEncoding=Encoding.UTF8};
 using(var p=Process.Start(info)){
 var output=p.StandardOutput.ReadToEndAsync();var err=p.StandardError.ReadToEndAsync();
 var data=Encoding.UTF8.GetBytes(text);
 await p.StandardInput.BaseStream.WriteAsync(data,0,data.Length);p.StandardInput.Close();
 if(!await Task.Run(()=>p.WaitForExit(15000))){p.Kill();throw new TaskCanceledException();}
 string result=await output;await err;
 if(p.ExitCode!=0||String.IsNullOrWhiteSpace(result))throw new ApplicationException("Invalid Python syntax. Retry or switch model.");
 return result.TrimEnd().Replace("\r\n","\n").Replace("\n","\r\n");
 }
 }
}
