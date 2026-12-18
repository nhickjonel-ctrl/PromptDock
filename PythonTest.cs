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
 if(r.RequestUri.Host!="api.openai.com"||!(await r.Content.ReadAsStringAsync()).Contains("Python 3"))throw new Exception();
 return new HttpResponseMessage{Content=new StringContent(Json().Serialize(new{status="completed",output=new[]{new{type="message",content=new[]{new{type="output_text",text=sample}}}}}))};}}
 public static async void Test(Desk d){
 try{
 d.opt=new Options{Codex=false,Secret=Options.Protect("dummy"),Notices=false,History=true};
 client=new HttpClient(new Fake());
 d.Reveal();await Task.Delay(200);
 if(!d.Visible)throw new Exception("show");
 d.Toggle();if(d.Visible)throw new Exception("hide");
 d.Toggle();d.opt.Auto=false;Fake.sample="```python\nprint(42)\n```";d.input.Text="hello";d.py.PerformClick();
 for(int i=0;i<50&&d.busy;i++)await Task.Delay(100);
 if(d.latest!="print(42)"||d.input.Text!=""||d.memory.Count!=2)throw new Exception("submission");
 d.Clear();if(d.latest!=null||d.memory.Count!=0)throw new Exception("clear");
 Console.WriteLine("PASS Python button + request + code extraction");
 }catch(Exception e){Console.WriteLine(e);Environment.ExitCode=1;}finally{d.Close();}}
}
class Tests{
 [STAThread]static void Main(){Application.EnableVisualStyles();var d=new Desk();d.FormClosed+=delegate{Application.ExitThread();};d.BeginInvoke((Action)(()=>Desk.Test(d)));Application.Run();}}


