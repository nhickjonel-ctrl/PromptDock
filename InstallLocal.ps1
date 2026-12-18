$ErrorActionPreference='Stop'
$root=Join-Path $env:LOCALAPPDATA 'PromptDock\Local'
New-Item -ItemType Directory -Force -Path $root | Out-Null
function Save-VerifiedPackage($url,$name,$hash){
 $file=Join-Path $root $name
 if((Test-Path $file) -and (Get-FileHash $file).Hash -eq $hash){return}
 & curl.exe -fLsS --retry 2 -o "$file.part" $url
 if($LASTEXITCODE -or (Get-FileHash "$file.part").Hash -ne $hash){throw "Download or checksum failed for $name"}
 Move-Item -LiteralPath "$file.part" -Destination $file -Force
}
Save-VerifiedPackage 'https://github.com/ggml-org/llama.cpp/releases/download/b6500/llama-b6500-bin-win-cpu-x64.zip' 'runtime.zip' '73e00267e852e666a6fce2c3fb7a2603dd1934a37259f3f45c2c1b6983fa605a'
Save-VerifiedPackage 'https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/main/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf?download=true' 'coder.gguf' 'cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046'
Expand-Archive (Join-Path $root 'runtime.zip') -DestinationPath (Join-Path $root 'bin') -Force
Save-VerifiedPackage 'https://github.com/ggml-org/llama.cpp/releases/download/b6500/llama-b6500-bin-win-vulkan-x64.zip' 'vk.zip' 'd485ce9cdda9967d2b27a054bb7e16b57a56a332a4b54b2f02964b95ee591548'
Save-VerifiedPackage 'https://github.com/brettcannon/cpython-wasi-build/releases/download/v3.15.2/python-3.15.2-wasi_sdk-33.zip' 'py.zip' 'b8a63559c56760bbdc310dedb74fd69d10bcbafae26b705bea0ad353ad256888'
$python=Join-Path $env:LOCALAPPDATA 'Programs\Python\Python314\python.exe'
if(!(Test-Path $python)){throw 'Install per-user Python 3.14 including HTML documentation first.'}
& $python -m pip install 'wasmtime==51.0.0' 'black==26.12.0' psutil
if($LASTEXITCODE){throw 'Python dependencies failed'}
& $python -m zipfile -e (Join-Path $root 'vk.zip') (Join-Path $root 'vk')
if($LASTEXITCODE){throw 'Vulkan runtime extraction failed'}
& $python -m zipfile -e (Join-Path $root 'py.zip') (Join-Path $root 'wasi')
if($LASTEXITCODE){throw 'Interpreter extraction failed'}
& $python -I (Join-Path $PSScriptRoot 'knowledge.py')
if($LASTEXITCODE){throw 'Knowledge index failed'}
Save-VerifiedPackage 'https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf?download=true' 'coder7.gguf' '509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c'
