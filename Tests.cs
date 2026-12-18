using System;
using System.Net.Http;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Diagnostics;
public partial class Desk {
 class Fake:HttpMessageHandler{
 public static string sample="αβ\r\n    code\n"+new string('z',120000);
 protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage r,System.Threading.CancellationToken ct){
 await Task.Delay(80);
 if(r.RequestUri.Host!="api.openai.com"||!(await r.Content.ReadAsStringAsync()).Contains("hello"))throw new Exception();
 return new HttpResponseMessage{Content=new StringContent(Json().Serialize(new{status="completed",output=new[]{new{type="message",content=new[]{new{type="output_text",text=sample}}}}}))};}}
 public static async void Test(Desk d){
 try{
 d.opt=new Options{Codex=false,Secret=Options.Protect("dummy"),Notices=false,History=true};
 client=new HttpClient(new Fake());
 d.Reveal();await Task.Delay(200);
 if(!d.Visible)throw new Exception("show");
 d.Toggle();if(d.Visible)throw new Exception("hide");
 d.Toggle();d.input.Text="hello";d.Submit();
 for(int i=0;i<50&&d.busy;i++)await Task.Delay(100);
 if(d.latest!=Fake.sample||d.input.Text!=""||d.memory.Count!=2||Clipboard.GetText()!=Fake.sample)throw new Exception("submission");
 d.Clear();if(d.latest!=null||d.memory.Count!=0)throw new Exception("clear");
 Console.WriteLine("PASS show hide DPAPI async submission history exact clipboard clear");
 bool old=Starts();if(!old){try{Startup(true);if(!Starts())throw new Exception("startup");}finally{Startup(false);}}
 Console.WriteLine("Startup restored "+(old==Starts()));
 var p=Process.GetCurrentProcess();d.Hide();await Task.Delay(1000);var t=p.TotalProcessorTime;await Task.Delay(5000);p.Refresh();Console.WriteLine("CPU ms / 5s "+(p.TotalProcessorTime-t).TotalMilliseconds+" WS "+p.WorkingSet64);
 }catch(Exception e){Console.WriteLine(e);Environment.ExitCode=1;}finally{d.Close();}}
}
class Tests{
 [STAThread]static void Main(){Application.EnableVisualStyles();var d=new Desk();d.FormClosed+=delegate{Application.ExitThread();};d.BeginInvoke((Action)(()=>Desk.Test(d)));Application.Run();}}

