param([switch]$Editions)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
. .\build.ps1
New-Item -ItemType Directory -Force dist | Out-Null
foreach($name in 'vcruntime140','vcruntime140_1','msvcp140','msvcp140_codecvt_ids'){
 $sig=Get-AuthenticodeSignature "$env:windir\System32\$name.dll"
 if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation'){throw "Invalid runtime signature $name"}
}
curl.exe -fsSL https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/raw/main/LICENSE -o dist\LICENSE-Qwen
if($LASTEXITCODE){throw 'Qwen license download failed'}
curl.exe -fsSL https://raw.githubusercontent.com/ggml-org/llama.cpp/b6500/LICENSE -o dist\LICENSE-llama.cpp
if($LASTEXITCODE){throw 'llama.cpp license download failed'}
& $compiler /nologo /target:winexe /define:FULL /optimize+ /platform:x64 /win32icon:dock.ico /out:dist\stub.exe /resource:PromptDock.exe,app /resource:PromptDockSetup.exe,uninstaller /r:Microsoft.CSharp.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll Setup.cs Bundle.cs
if($LASTEXITCODE){throw 'Bundle build failed'}
if($Editions){
 foreach($edition in 'Lite','Standard','Pro'){
  $flags='FULL;EDITION;'+$edition.ToUpperInvariant()
  & $compiler /nologo /target:winexe "/define:$flags" /optimize+ /platform:x64 /win32icon:dock.ico "/out:dist\$edition.stub.exe" /resource:PromptDock.exe,app /resource:PromptDockSetup.exe,uninstaller /r:Microsoft.CSharp.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll Setup.cs Bundle.cs
  if($LASTEXITCODE){throw "$edition compile failed"}
 }
 & "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -I pack_offline.py --editions
 if($LASTEXITCODE){throw 'Packing editions failed'}
 foreach($edition in 'Lite','Standard','Pro'){
  $exe=(Resolve-Path "dist\PromptDock-$edition-x64.exe").Path
  $p=Start-Process -FilePath $exe -ArgumentList /verify -PassThru -Wait -WindowStyle Hidden -RedirectStandardError "dist\$edition.log"
  if($p.ExitCode -ne 0){Get-Content "dist\$edition.log";throw "$edition test failed"}
  Get-FileHash $exe | Format-List
 }
 return
}
& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe" -I pack_offline.py
if($LASTEXITCODE){throw 'Packing failed'}
$exe=(Resolve-Path dist\PromptDock-Offline-x64.exe).Path
$p=Start-Process -FilePath $exe -ArgumentList /verify -PassThru -Wait -WindowStyle Hidden -RedirectStandardError dist\verification.log
if($p.ExitCode -ne 0){Get-Content dist\verification.log;throw 'Offline test failed'}
Get-FileHash $exe | Format-List
