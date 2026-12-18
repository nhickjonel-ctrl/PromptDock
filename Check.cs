using System;
using System.Windows.Forms;
class Check{
[STAThread]static void Main(){
var t=new TextBox{Multiline=true,WordWrap=false,MaxLength=0,Width=150,Height=20};
var f=new Form();f.Controls.Add(t);f.Show();
string s=String.Concat(System.Linq.Enumerable.Repeat(new string('a',480)+"\r\n",10))+"last line";
t.SelectedText=s;Console.WriteLine(t.Text.Length+" "+s.Length+" "+(s==t.Text));f.Close();}}
