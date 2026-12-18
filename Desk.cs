using System;
using System.IO;
using System.Text;


using System.Drawing;
using System.Windows.Forms;
using System.Security.Cryptography;
using System.Runtime.InteropServices;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using Microsoft.Win32;

public class Options {
 public string Mode="Automatic Detection", Toggle="Ctrl+Alt+Space", Copy="Ctrl+Alt+C", Theme="Automatic";
 public int Timeout=2; public string Speed="Automatic";
 public int Width=184, Transparency=87;
 public bool Auto=true, History=false, Notices=true;
}
public partial class Desk:Form {
 [DllImport("user32.dll",SetLastError=true)]static extern bool RegisterHotKey(IntPtr h,int id,uint mods,uint key);
 [DllImport("user32.dll")]static extern bool UnregisterHotKey(IntPtr h,int id);
 [DllImport("user32.dll")]static extern int RegisterWindowMessage(string name);
 [DllImport("user32.dll")]static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")]static extern bool SetProcessDpiAwarenessContext(IntPtr mode);
 [DllImport("user32.dll")]static extern uint GetDpiForWindow(IntPtr h);
 [DllImport("dwmapi.dll")]static extern int DwmSetWindowAttribute(IntPtr h,int attr,ref int value,int size);
 static int created=RegisterWindowMessage("TaskbarCreated");
 static string folder=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"PromptDock"), file=Path.Combine(folder,"settings.json");
 const string run=@"Software\Microsoft\Windows\CurrentVersion\Run";
 public static JavaScriptSerializer Json(){return new JavaScriptSerializer{MaxJsonLength=int.MaxValue};}
 Options opt=new Options();
 TextBox input=new TextBox{Multiline=true,WordWrap=false,MaxLength=0,BorderStyle=BorderStyle.None,AcceptsReturn=true};
 Button py=new Button{Text="Py",AccessibleName="Solve in Python",FlatStyle=FlatStyle.Flat,TabStop=false,Cursor=Cursors.Hand};
 Button send=new Button{Text="↑",AccessibleName="Send in selected mode",FlatStyle=FlatStyle.Flat,TabStop=false};
 Label state=new Label{TextAlign=ContentAlignment.MiddleCenter};
 NotifyIcon tray=new NotifyIcon{Text="PromptDock",Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath)};
 Timer pulse=new Timer{Interval=300}, reset=new Timer{Interval=2600};
 List<object> memory=new List<object>();
 int generation,frame;
 bool busy,ready,closing;
 string latest;
 Form settings;
 static bool Starts(){using(var k=Registry.CurrentUser.OpenSubKey(run))return k!=null&&k.GetValue("PromptDock")!=null;}
 static void Startup(bool yes){using(var k=Registry.CurrentUser.CreateSubKey(run)){if(yes)k.SetValue("PromptDock","\""+Application.ExecutablePath+"\"");else k.DeleteValue("PromptDock",false);}}
 static bool Decode(string shortcut,out uint mods,out uint key){
 mods=0;key=0;
 foreach(string token in shortcut.Split('+')){
 string t=token.Trim().ToUpperInvariant();
 if(t=="CTRL")mods|=2;else if(t=="ALT")mods|=1;else if(t=="SHIFT")mods|=4;
 else if(key==0&&System.Text.RegularExpressions.Regex.IsMatch(t,"^([A-Z]|SPACE|F[1-9]|F1[01])$"))key=(uint)(Keys)Enum.Parse(typeof(Keys),t,true);
 else return false;}
 return (mods&3)!=0&&key!=0;
 }
 bool Bind(int id,string s){uint m,k;return Decode(s,out m,out k)&&RegisterHotKey(Handle,id,m|16384,k);}
 void Unbind(){UnregisterHotKey(Handle,1);UnregisterHotKey(Handle,2);}
 bool BindBoth(Options o){bool a=Bind(1,o.Toggle),b=Bind(2,o.Copy);return a&&b;}
 public Desk(){
 Text="PromptDock";FormBorderStyle=FormBorderStyle.None;ShowInTaskbar=false;TopMost=true;StartPosition=FormStartPosition.Manual;
 Font=new Font("Segoe UI",9);MouseDown+=delegate{input.Focus();};send.FlatAppearance.BorderSize=0;send.Cursor=Cursors.Hand;
 Controls.AddRange(new Control[]{input,state,send,py});
 var hint=new Label{Text="Ask…",AutoSize=true,ForeColor=Color.Silver,BackColor=Color.Transparent};input.Controls.Add(hint);hint.Click+=delegate{input.Focus();};input.TextChanged+=delegate{hint.Visible=input.TextLength==0;};
 state.TextChanged+=delegate{if(Visible)Arrange();};py.FlatAppearance.BorderSize=0;py.Click+=delegate{Submit();};send.Click+=delegate{if(busy)CancelRequest();else Submit();};
 
 pulse.Tick+=delegate{state.Text=new string('.',1+frame++%3);};
 reset.Tick+=delegate{reset.Stop();state.Text="";tray.Text="PromptDock";};
 var menu=new ContextMenuStrip();
 menu.Items.Add("Show AI Input",null,delegate{Reveal();});
 menu.Items.Add("Hide AI Input",null,delegate{Hide();});
 menu.Items.Add("Settings",null,delegate{Configure();});
 var transparency=new ToolStripMenuItem("Transparency");
 menu.Items.Add(transparency);
 foreach(int preset in new[]{0,25,50,75,87,90,96}){
 int value=preset;
 string label=value+"%"+(value==0?" (opaque)":value==87?" (default)":value==96?" (faintest)":"");
 var item=new ToolStripMenuItem(label){Tag=value};
 item.Click+=delegate{
 if(value==opt.Transparency)return;
 var n=Clone();n.Transparency=value;
 try{Save(n,Starts());}catch(Exception ex){Report("Error",Error(ex),true);}
 };
 transparency.DropDownItems.Add(item);
 }
 var custom=new ToolStripMenuItem("Custom…");
 custom.Click+=delegate{Configure(true);};
 transparency.DropDownItems.Add(custom);
 menu.Opening+=delegate{
 transparency.Text="Transparency ("+opt.Transparency+"%)";
 transparency.Enabled=settings==null;
 bool matched=false;
 foreach(ToolStripMenuItem item in transparency.DropDownItems){
 item.Checked=object.Equals(item.Tag,opt.Transparency);
 matched|=item.Checked;
 }
 custom.Checked=!matched;
 };
 release.Tick+=delegate{StopWorker();};
 var modes=new ToolStripMenuItem("Answer mode");menu.Items.Add(modes);
 foreach(string m in Modes){
 var item=new ToolStripMenuItem(m);
 item.Click+=delegate{var n=Clone();n.Mode=m;Save(n,Starts());};
 modes.DropDownItems.Add(item);}
 modes.DropDownOpening+=delegate{foreach(ToolStripMenuItem item in modes.DropDownItems)item.Checked=item.Text==opt.Mode;};
 menu.Items.Add("Cancel request     Ctrl+. (in input)",null,delegate{CancelRequest();});
 menu.Items.Add("Clear Conversation",null,delegate{Clear();Report("Cleared","Conversation and latest response cleared.");});
 var boot=new ToolStripMenuItem("Start with Windows");menu.Items.Add(boot);
 menu.Opening+=delegate{boot.Checked=Starts();};
 boot.Click+=delegate{Startup(!Starts());};
 menu.Items.Add("Restart Application",null,delegate{System.Diagnostics.Process.Start(Application.ExecutablePath,"--restart");Close();});
 menu.Items.Add("Exit",null,delegate{Close();});
 tray.ContextMenuStrip=menu;tray.MouseClick+=delegate(object s,MouseEventArgs e){if(e.Button==MouseButtons.Left)Toggle();};
 string warning=null;
 try{if(File.Exists(file))opt=Json().Deserialize<Options>(File.ReadAllText(file))??new Options();}
 catch{warning="Settings unreadable. Review Settings.";}
 var h=Handle;ready=true;watch=Watch;reorder=SetWinEventHook(0x8004,0x8004,IntPtr.Zero,watch,0,0,2);foreground=SetWinEventHook(3,3,IntPtr.Zero,watch,0,0,2);Arrange();tray.Visible=true;
 if(!BindBoth(opt))warning="Shortcut unavailable. Change it in Settings.";
 if(warning!=null)Report("Error",warning,true);
 }
 Options Clone(){return Json().Deserialize<Options>(Json().Serialize(opt));}
 void Save(Options n,bool boot){
 Unbind();if(!BindBoth(n)){Unbind();BindBoth(opt);throw new ApplicationException("Shortcut invalid or in use. Try Ctrl+Alt+K.");}
 bool old=Starts();
 try{
 Directory.CreateDirectory(folder);File.WriteAllText(file+".tmp",Json().Serialize(n));
 if(boot!=old)Startup(boot);
 if(File.Exists(file))File.Replace(file+".tmp",file,null);else File.Move(file+".tmp",file);
 }catch{Unbind();BindBoth(opt);if(boot!=old)Startup(old);throw;}
 if(n.History!=opt.History){memory.Clear();generation++;}
 opt=n;Arrange();
 }
 void Clear(){generation++;memory.Clear();latest=null;}
 delegate void WinEvent(IntPtr hook,uint evt,IntPtr hwnd,int obj,int child,uint thread,uint time);
 [DllImport("user32.dll")]static extern IntPtr SetWinEventHook(uint first,uint last,IntPtr module,WinEvent cb,uint pid,uint tid,uint flags);
 [DllImport("user32.dll")]static extern bool UnhookWinEvent(IntPtr hook);
 [DllImport("user32.dll")]static extern bool SetWindowPos(IntPtr hwnd,IntPtr after,int x,int y,int w,int h,uint flags);
 [DllImport("user32.dll")]static extern IntPtr GetWindow(IntPtr hwnd,uint cmd);
 WinEvent watch;
 IntPtr reorder,foreground;
 bool pending;
 void RaiseDock(){
 pending=false;
 if(closing||!Visible)return;
 var bar=FindWindow("Shell_TrayWnd",null);
 for(IntPtr w=GetWindow(Handle,3);w!=IntPtr.Zero;w=GetWindow(w,3)){
 if(w==bar){SetWindowPos(Handle,new IntPtr(-1),0,0,0,0,19);break;}
 }
 }
 void Watch(IntPtr hook,uint evt,IntPtr hwnd,int obj,int child,uint thread,uint time){
 if(closing||pending||!Visible|| (evt==0x8004&&obj!=0&&obj!=-4))return;
 pending=true;BeginInvoke((Action)RaiseDock);
 }
 void Toggle(){if(Visible)Hide();else Reveal();}
 void Reveal(){if(settings!=null){settings.Activate();return;}Arrange();Show();RaiseDock();SetForegroundWindow(Handle);input.Focus();}
 [DllImport("user32.dll")]static extern IntPtr FindWindow(string cls,string title);
 [DllImport("user32.dll")]static extern IntPtr FindWindowEx(IntPtr parent,IntPtr after,string cls,string title);
 [DllImport("user32.dll")]static extern bool GetWindowRect(IntPtr h,out Rect r);
 struct Rect {public int left,top,right,bottom;}
 void Arrange(){
 var area=Screen.PrimaryScreen.WorkingArea;
 float scale=GetDpiForWindow(Handle)/96f;
 Func<int,int> px=d=>(int)Math.Round(d*scale);
 int w=Math.Min(area.Width-12,px(Math.Max(140,Math.Min(900,opt.Width))));
 int h=px(28);
 Rect r;
 var task=FindWindow("Shell_TrayWnd",null);
 var notify=FindWindowEx(task,IntPtr.Zero,"TrayNotifyWnd",null);
 int x=area.Right-w-px(6),y=area.Bottom-h-px(6);
 if(notify!=IntPtr.Zero&&GetWindowRect(notify,out r)&&Math.Abs(r.top-area.Bottom)<=px(2)&&r.bottom-r.top>=h&&r.bottom<=Screen.PrimaryScreen.Bounds.Bottom+2&&r.left-w-px(8)>area.Left+area.Width*0.65){
 x=r.left-w-px(8);y=r.top+(r.bottom-r.top-h)/2;
 }
 Bounds=new Rectangle(x,y,w,h);
 input.SetBounds(px(7),px(5),w-px(state.Text==""?68:124),h-px(8));
 state.SetBounds(w-px(114),0,px(57),h);
 state.Visible=state.Text!="";
 py.SetBounds(w-px(57),0,px(30),h);
 send.SetBounds(w-px(27),0,px(27),h);
 bool dark=opt.Theme=="Dark"||(opt.Theme=="Automatic"&&Convert.ToInt32(Registry.GetValue(@"HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize","SystemUsesLightTheme",1))==0);
 BackColor=input.BackColor=py.BackColor=send.BackColor=dark?Color.FromArgb(34,35,39):Color.FromArgb(245,247,251);
 input.ForeColor=state.ForeColor=py.ForeColor=send.ForeColor=dark?Color.White:Color.Black;
 double idle=1-Math.Min(96,Math.Max(0,opt.Transparency))/100.0;
 Opacity=idle;
 int corner=2;DwmSetWindowAttribute(Handle,33,ref corner,4);
 } protected override void WndProc(ref Message m){
 base.WndProc(ref m);
 if(!ready||closing)return;
 if(m.Msg==786){if(m.WParam.ToInt32()==1)Toggle();else Recopy();}
 if(m.Msg==created){tray.Visible=false;tray.Visible=true;}
 if(m.Msg==created||m.Msg==26||m.Msg==126||m.Msg==736||m.Msg==794)BeginInvoke((Action)Arrange);
 }
 protected override bool ProcessCmdKey(ref Message m,Keys k){
 if(k==(Keys.Control|Keys.OemPeriod)){CancelRequest();return true;}
 if(k==Keys.Escape){Hide();return true;}
 if(k==Keys.Enter){Submit();return true;}
 if(k==(Keys.Shift|Keys.Enter)){input.SelectedText=Environment.NewLine;return true;}
 return base.ProcessCmdKey(ref m,k);}
 void Report(string badge,string message,bool error=false){
 if(closing)return;
 tray.Text="PromptDock • "+message.Substring(0,Math.Min(47,message.Length));
 if(!busy){state.Text=badge;reset.Stop();reset.Start();}
 if(opt.Notices&&(error||!Visible))tray.ShowBalloonTip(2200,"PromptDock",message,error?ToolTipIcon.Warning:ToolTipIcon.Info);}
 static string Error(Exception e){
 if(e is ApplicationException)return e.Message;
 if(e is TaskCanceledException)return "Request timed out. Try again.";


 return "Operation failed. Check settings and try again.";}
 async Task CopyText(string s){
 if(s==null){Report("Empty","No response available.",true);return;}
 for(int i=0;i<6&&!closing;i++){
 try{Clipboard.SetText(s,TextDataFormat.UnicodeText);Report("Copied","Response copied.");return;}
 catch(ExternalException){} await Task.Delay(100);}
 Report("Retry","Clipboard busy. Retry with "+opt.Copy,true);}
 async void Recopy(){await CopyText(latest);}
 async void Submit(){
 string prompt=input.Text;if(busy||String.IsNullOrWhiteSpace(prompt))return;
 busy=true;send.Text="×";send.AccessibleName="Cancel";py.Enabled=false;reset.Stop();state.Text="…";pulse.Start();tray.Text="PromptDock • Working";
 int id=generation;
 try{
 var messages=new List<object>(memory);messages.Add(new{role="user",content=prompt});
 string answer=await Solve(prompt,opt.Mode);
 if(closing||cancelled||id!=generation)return;
 latest=answer;
 if(opt.History){
 messages.Add(new{role="assistant",content=answer});
 string serialized=Json().Serialize(messages);
 if(serialized.Length>130000){
 var summary=new StringBuilder("Compressed earlier context: ");
 foreach(object msg in messages){
 var entry=Json().Deserialize<Dictionary<string,string>>(Json().Serialize(msg));
 var content=entry["content"];
 summary.AppendLine(entry["role"]+": "+content.Substring(0,Math.Min(300,content.Length)));
 }
 var prior=summary.ToString();
 if(prior.Length>30000)prior=prior.Substring(0,10000)+" [compressed] "+prior.Substring(prior.Length-20000);
 messages=new List<object>{new{role="user",content=prior}};
 }
 memory=messages;}
 if(input.Text==prompt)input.Clear();
 pulse.Stop();busy=false;
 if(opt.Auto)await CopyText(answer);else Report("Ready","Response ready. Press "+opt.Copy);
 }catch(Exception e){busy=false;if(cancelled){Report("Stopped","Cancelled.");return;}var detail=Error(e);Report(detail.Contains("timed out")?"Timeout":"Retry",detail,true);}
 finally{if(!closing){pulse.Stop();busy=false;send.Text="↑";send.AccessibleName="Send";py.Enabled=true;if(id!=generation)Report("Reset","Conversation reset.");if(Visible)input.Focus();}}}
 void Configure(bool focusTransparency=false){
 if(settings!=null){settings.Activate();return;}Hide();
 using(var f=new Form{Text="PromptDock  /  Settings",Font=Font,StartPosition=FormStartPosition.CenterScreen,ClientSize=new Size(450,535),FormBorderStyle=FormBorderStyle.FixedDialog,MaximizeBox=false,MinimizeBox=false,AutoScaleMode=AutoScaleMode.Dpi,AutoScaleDimensions=new SizeF(96,96)}){
 settings=f;
 int y=14;
 Action<string,Control> row=(title,c)=>{f.Controls.Add(new Label{Text=title,AutoSize=true,Left=18,Top=y+3});c.SetBounds(196,y,234,27);f.Controls.Add(c);y+=35;};
 var mode=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList};mode.Items.AddRange(Modes);mode.SelectedItem=opt.Mode;row("Answer mode",mode);
 var speed=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Items={"Automatic","Fast","Smart","Deep Reasoning"},SelectedItem=opt.Speed};row("Processing",speed);
 string editionFile=Path.Combine(Application.StartupPath,"Engine","Local","edition.txt");
 string edition=File.Exists(editionFile)?File.ReadAllText(editionFile).Trim():"";
 string modelLabel=edition=="Lite"?"Lite · 0.5B":edition=="Standard"?"Standard · 1.5B":edition=="Pro"?"Pro · 7B":File.Exists(Path.Combine(Application.StartupPath,"Engine","PromptDock.engine"))?"1.5B CPU":"7B or 1.5B";
 row("Local model",new Label{Text="Qwen Coder "+modelLabel});
 var timeout=new NumericUpDown{Minimum=1,Maximum=15,Value=Math.Max(1,Math.Min(opt.Timeout,15))};row("Python timeout (s)",timeout);
 var toggle=new TextBox{Text=opt.Toggle};row("Show / hide",toggle);
 var copy=new TextBox{Text=opt.Copy};row("Copy latest",copy);
 var width=new NumericUpDown{Minimum=140,Maximum=900,Value=opt.Width};row("Width (DIP)",width);
 var alpha=new NumericUpDown{Maximum=96,Value=Math.Min(96,Math.Max(0,opt.Transparency))};row("Transparency (%)",alpha);
 if(focusTransparency)f.Shown+=delegate{alpha.Focus();alpha.Select(0,alpha.Text.Length);};
 var theme=new ComboBox{Items={"Automatic","Light","Dark"},DropDownStyle=ComboBoxStyle.DropDownList,SelectedItem=opt.Theme};row("Theme",theme);
 var start=new CheckBox{Checked=Starts(),Text="Start with Windows"};row("Preferences",start);
 var auto=new CheckBox{Checked=opt.Auto,Text="Copy automatically"};row("",auto);
 var history=new CheckBox{Checked=opt.History,Text="Remember this session"};row("",history);
 var notices=new CheckBox{Checked=opt.Notices,Text="Show notifications"};row("",notices);
 var status=new Label{Left=16,Top=y,Width=420,Height=30,Text="Offline. Test runs print(6 * 7) in isolation."};f.Controls.Add(status);
 var test=new Button{Text="Test Python",Left=16,Top=490,Width=150,Height=32};
 var save=new Button{Text="Save",Left=330,Top=490,Width=100,Height=32};f.Controls.AddRange(new Control[]{test,save});f.AcceptButton=save;
 Func<Options> read=delegate{
 var n=Clone();n.Mode=mode.Text;n.Timeout=(int)timeout.Value;n.Speed=speed.Text;
 n.Toggle=toggle.Text.Trim();n.Copy=copy.Text.Trim();n.Width=(int)width.Value;n.Transparency=(int)alpha.Value;n.Theme=theme.Text;n.Auto=auto.Checked;n.History=history.Checked;n.Notices=notices.Checked;return n;};
 test.Click+=async delegate{test.Enabled=false;status.Text="Checking interpreter…";try{status.Text=(await Solve("print(6 * 7)","Output Only",true)).Trim()=="42"?"Interpreter passed.":"Interpreter failed.";}catch(Exception e){status.Text=Error(e);}finally{test.Enabled=true;}};
 save.Click+=delegate{try{Save(read(),start.Checked);f.Close();}catch(Exception e){status.Text=Error(e);}};
 try{f.ShowDialog();}finally{settings=null;}}
 }
 protected override void OnFormClosing(FormClosingEventArgs e){closing=true;ready=false;StopWorker();release.Dispose();UnhookWinEvent(reorder);UnhookWinEvent(foreground);Unbind();tray.Visible=false;tray.ContextMenuStrip.Dispose();tray.Dispose();pulse.Dispose();reset.Dispose();base.OnFormClosing(e);}
 [STAThread]static void Main(string[] args){
 SetProcessDpiAwarenessContext(new IntPtr(-4));Application.EnableVisualStyles();
 using(var mutex=new System.Threading.Mutex(false,"Local\\PromptDock.Utility")){
 try{if(!mutex.WaitOne(args.Length>0?5000:0))return;}catch(System.Threading.AbandonedMutexException){}
 var d=new Desk();Application.ThreadException+=delegate(object sender,System.Threading.ThreadExceptionEventArgs e){d.Report("Error",Error(e.Exception),true);};
 d.FormClosed+=delegate{Application.ExitThread();};
 if(args.Length>0&&args[0]=="--show")d.Reveal();
 Application.Run();}}
}










