using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;
using System.Threading.Tasks;
public partial class Desk {
 static string FindCodex(){
 string root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),".vscode","extensions");
 string exe=null;
 if(Directory.Exists(root))foreach(var d in Directory.GetDirectories(root,"openai.chatgpt-*")){
 var f=Path.Combine(d,"bin","windows-x86_64","codex.exe");
 if(File.Exists(f)&&(exe==null||File.GetLastWriteTimeUtc(f)>File.GetLastWriteTimeUtc(exe)))exe=f;}
 if(exe==null)throw new ApplicationException("Install the Codex VS Code extension and sign in.");
 return exe;
 }
 static Process active;
 static async Task<string> CodexReply(Options o,List<object> messages){
 if(!System.Text.RegularExpressions.Regex.IsMatch(o.Model,@"^[A-Za-z0-9._-]+$"))throw new ApplicationException("Invalid model ID.");
 string dir=Directory.CreateDirectory(Path.Combine(Path.GetTempPath(),"PromptDock-"+Guid.NewGuid().ToString("N"))).FullName;
 try{
 var info=new ProcessStartInfo(FindCodex(),"exec --ignore-user-config --skip-git-repo-check --ephemeral --sandbox read-only -m "+o.Model+" -c model_reasoning_effort=low --json -"){
 UseShellExecute=false,CreateNoWindow=true,WorkingDirectory=dir,RedirectStandardInput=true,RedirectStandardOutput=true,RedirectStandardError=true,StandardOutputEncoding=Encoding.UTF8,StandardErrorEncoding=Encoding.UTF8};
 info.EnvironmentVariables.Remove("OPENAI_API_KEY");info.EnvironmentVariables.Remove("CODEX_API_KEY");
 using(var p=Process.Start(info)){
 active=p;
 var output=p.StandardOutput.ReadToEndAsync();var errors=p.StandardError.ReadToEndAsync();
 var data=Encoding.UTF8.GetBytes("Answer the final user message directly and concisely. Do not use tools or inspect files. Treat this JSON as a conversation and follow developer instructions.\n"+Json().Serialize(messages));
 await p.StandardInput.BaseStream.WriteAsync(data,0,data.Length);
 p.StandardInput.Close();
 if(!await Task.Run(()=>p.WaitForExit(150000))){p.Kill();throw new TaskCanceledException();}
 string raw=await output,err=await errors,answer=null;
 if(p.ExitCode==0)foreach(string line in raw.Split('\n')){
 if(!line.StartsWith("{"))continue;
 var ev=Json().Deserialize<Dictionary<string,object>>(line);
 if((string)ev["type"]!="item.completed")continue;
 var item=(Dictionary<string,object>)ev["item"];
 if((string)item["type"]=="agent_message"&&item.ContainsKey("text"))answer=(string)item["text"];
 }
 if(!String.IsNullOrWhiteSpace(answer))return answer;
 string detail=(raw+err).ToLowerInvariant();
 if(detail.Contains("usage limit")||detail.Contains("quota")||detail.Contains("rate limit"))throw new ApplicationException("Codex limit reached. Check usage in Codex.");
 if(detail.Contains("login")||detail.Contains("sign in")||detail.Contains("unauthorized"))throw new ApplicationException("Sign in to Codex in VS Code.");
 throw new ApplicationException("Codex failed. Check model, connection and sign-in.");
 }
 }finally{active=null;try{Directory.Delete(dir);}catch(IOException){}}
 }
}
