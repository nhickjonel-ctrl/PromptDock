from pathlib import Path
p=Path('Desk.cs')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('public int Width=','public int Timeout=2; public string Speed="Automatic";\n public int Width=')
s=s.replace('menu.Items.Add("Clear Conversation"', '''menu.Items.Add("Cancel request     Ctrl+Esc (in input)",null,delegate{CancelRequest();});
 menu.Items.Add("Clear Conversation"''').replace('Ctrl+Esc (in input)','Ctrl+. (in input)')
s=s.replace('if(k==Keys.Escape)', 'if(k==(Keys.Control|Keys.OemPeriod)){CancelRequest();return true;}\n if(k==Keys.Escape)')
s=s.replace('row("Python",new Label{Text="CPython  /  WebAssembly"});','''var speed=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Items={"Automatic","Fast","Smart","Deep Reasoning"},SelectedItem=opt.Speed};row("Processing",speed);''')
s=s.replace('row("Acceleration",new Label{Text="Automatic GPU or CPU"});','''var timeout=new NumericUpDown{Minimum=1,Maximum=15,Value=Math.Max(1,Math.Min(opt.Timeout,15))};row("Python timeout (s)",timeout);''')
s=s.replace('n.Mode=mode.Text;', 'n.Mode=mode.Text;n.Timeout=(int)timeout.Value;n.Speed=speed.Text;')
s=s.replace('if(opt.History){messages.Add(new{role="assistant",content=answer});memory=messages;}','''if(opt.History){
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
 memory=messages;}''')
s=s.replace('busy=false;var detail=Error(e);','busy=false;if(cancelled){Report("Stopped","Cancelled.");return;}var detail=Error(e);')
s=s.replace('Text="↑",AccessibleName="Send"', 'Text="↑",AccessibleName="Send in selected mode"')
s=s.replace('py.Click+=delegate{Submit();};send.Click+=delegate{Submit();};','py.Click+=delegate{Submit();};send.Click+=delegate{if(busy)CancelRequest();else Submit();};')
s=s.replace('busy=true;send.Enabled=py.Enabled=false;', 'busy=true;send.Text="×";send.AccessibleName="Cancel";py.Enabled=false;')
s=s.replace('busy=false;send.Enabled=py.Enabled=true;', 'busy=false;send.Text="↑";send.AccessibleName="Send";py.Enabled=true;')
s=s.replace('if(closing||id!=generation)return;', 'if(closing||cancelled||id!=generation)return;')
p.write_text(s,encoding='utf-8-sig')
p=Path('Offline.cs')
s=p.read_text().replace(' bool solving;', ''' bool solving,cancelled;
 void CancelRequest(){if(solving){cancelled=true;StopWorker();}}''')
s=s.replace('solving=true;','cancelled=false;solving=true;').replace('new{prompt,mode,history=', 'new{prompt,mode,speed=opt.Speed,timeout=opt.Timeout,history=')
s=s.replace('class Result {','class Result {public bool low {get;set;}')
s=s.replace('if(reply.error!=null)', 'release.Interval=reply.low?5000:90000;\n if(reply.error!=null)')
s=s.replace('if(closing)break;', 'if(closing||cancelled)break;')
s=s.replace('Task.Delay(180000)','Task.Delay(300000)')
p.write_text(s)
