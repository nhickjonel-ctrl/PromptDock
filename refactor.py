from pathlib import Path
p=Path('Desk.cs')
s=p.read_text(encoding='utf-8-sig')
def cut(a,b,t=''):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+t+s[j:]
cut(' public bool Local=', ' Toggle=', ' public string Mode="Automatic Detection",')
cut(' public static string Protect','public partial class Desk','}\n')
cut(' static HttpClient',' public static JavaScriptSerializer')
cut(' Options opt=', ' TextBox input',' Options opt=new Options();\n')
cut(' var models=', ' menu.Items.Add("Clear', ''' release.Tick+=delegate{StopWorker();};
 var modes=new ToolStripMenuItem("Answer mode");menu.Items.Add(modes);
 foreach(string m in Modes){
 var item=new ToolStripMenuItem(m);
 item.Click+=delegate{var n=Clone();n.Mode=m;Save(n,Starts());};
 modes.DropDownItems.Add(item);}
 modes.DropDownOpening+=delegate{foreach(ToolStripMenuItem item in modes.DropDownItems)item.Checked=item.Text==opt.Mode;};
''')
cut(' IEnumerable<string> ModelNames',' Options Clone')
cut(' if(n.Local!=',' opt=n;', ' if(n.History!=opt.History){memory.Clear();generation++;}\n')
cut(' public static async Task<string> Ask',' async Task CopyText')
cut(' if(!opt.Local', ' busy=true;')
cut(' var request=new List<object>', ' if(closing||id', ' string answer=await Solve(prompt,opt.Mode);\n')
cut('Report(detail.StartsWith','detail,true);','Report(detail.Contains("timed out")?"Timeout":"Retry",')
cut(' var provider=', ' var toggle=', ''' var mode=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList};mode.Items.AddRange(Modes);mode.SelectedItem=opt.Mode;row("Answer mode",mode);
 row("Python",new Label{Text="CPython  /  WebAssembly"});
 row("Local model",new Label{Text="Qwen Coder 7B or 1.5B"});
 row("Acceleration",new Label{Text="Automatic GPU or CPU"});
''')
cut('Text=opt.Secret==',' var test=new Button','Text="Offline. Test runs print(6 * 7) in isolation."};f.Controls.Add(status);\n')
cut(' var n=Clone();n.Local=', ' n.Toggle=', ' var n=Clone();n.Mode=mode.Text;\n')
cut('test.Enabled=false;status.Text=', '}catch(Exception e){status.Text=', 'test.Enabled=false;status.Text="Checking interpreter…";try{status.Text=(await Solve("print(6 * 7)","Output Only",true)).Trim()=="42"?"Interpreter passed.":"Interpreter failed.";')
s=s.replace('Text="Test connection"','Text="Test Python"').replace('try{if(active!=null&&!active.HasExited)active.Kill();}catch{}','StopWorker();release.Dispose();').replace('using System.Net.Http;','').replace('using System.Net.Http.Headers;','').replace(' if(e is HttpRequestException)return "Cannot reach OpenAI. Check your connection.";', '').replace(' if(e is CryptographicException)return "Re-enter the API key in Settings.";', '').replace('Submit(true)','Submit()').replace('Submit(bool python=false)','Submit()').replace(', Secret=""','')
p.write_text(s,encoding='utf-8-sig')
