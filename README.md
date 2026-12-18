# PromptDock | Offline General Knowledge Assistant

PromptDock is a small Windows taskbar app for asking questions, studying, translating, and working with text. It runs locally after setup. By default, it copies the answer to your clipboard without displaying it in the taskbar.

## Choose your desktop edition

**Start with [Standard](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Standard-x64.exe) for most PCs.** Choose Lite if memory is tight. Choose Pro if you want the strongest results in our short test and have enough memory. All three use Qwen2.5-Coder Instruct Q4_K_M and include the same taskbar controls, private Python runtime and sandbox.

| Windows 10 or 11 x64 | Suggested hardware | Model download | Free space for setup | Installer |
| --- | --- | ---: | ---: | --- |
| [Lite · 0.5B](editions/Lite/README.md) | 4–8 GB RAM, older dual-core CPU | 491 MB | 1 GB | [Lite EXE · 61 MB](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Lite-x64.exe) |
| [Standard · 1.5B](editions/Standard/README.md) | 8 GB+ RAM, recent quad-core CPU | 1.12 GB | 2 GB | [Standard EXE · 85 MB](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Standard-x64.exe) |
| [Pro · 7B](editions/Pro/README.md) | 16 GB+ RAM, recent six-core CPU, preferably NVIDIA with 6 GB+ VRAM | 4.68 GB | 6 GB | [Pro EXE · 85 MB](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Pro-x64.exe) |

Press **Ctrl+Shift+Esc** and open **Performance** in Task Manager to check CPU, memory and dedicated GPU memory. These are recommendations based on model size and one test PC. Lite runs on CPU. Standard and Pro can use NVIDIA Vulkan when at least 1,550 MiB and 4,800 MiB of VRAM respectively are free. Otherwise they run the same model on CPU.

**Install one edition.** Exit PromptDock, run the unsigned EXE and confirm. Setup downloads and verifies the model, then tests it. Switching editions replaces the current engine and preserves settings. The space estimates exclude the EXE and any model file you bring yourself. For an offline PC, follow the model link in the edition guide and copy the EXE and matching GGUF together. [An earlier standalone CPU installer](#install-on-windows) is also available.

## Model comparison

| Edition | Exact answers | CPU median | RTX 4050 median | Suggested use |
| --- | ---: | ---: | ---: | --- |
| Lite | 4/12 | 0.44 s | CPU only | Definitions, short rewrites, simple facts |
| Standard | 5/12 | 0.84 s | 0.045 s | Everyday questions, summaries, small snippets |
| Pro | 8/12 | 4.29 s | 0.17 s | Multi-step questions, explanations, Python help |

We ran 12 short `ask:` questions on one i5-12450H laptop with 16 GB RAM and a 6 GB RTX 4050. Times are median wall-clock seconds per answer after warm-up. Most requested answers were a word or number. Longer responses and cold starts take more time. Other work ran during parts of the test, so timings are approximate.

The test covered four facts, four reasoning or arithmetic questions and four Python outputs. All three identified the Pacific Ocean but lost a point for giving a full sentence. Only Pro got the discount and time conversion right. All three missed the weekday question. For Python output, use **Output Only** to run the code directly.

Scoring ignored case, surrounding whitespace and trailing periods. This small test measures answer correctness and format compliance together. It cannot predict accuracy on all subjects, writing or long programs. [See the prompts, replies and timings](results/desktop_models.json) or [review the test script](compare_models.py).

## Ask your first question

1. Press **Ctrl+Alt+Space** or click the tray icon.
2. Type `ask: Why does the Moon look different throughout the month?` and press **Enter**.
3. Press **Ctrl+V** in a document or text editor to read the answer.

For everyday use, right-click the tray icon and select **Answer mode → General Assistant**. You can then leave out `ask:`. A fresh installation starts in **Automatic Detection**, which is geared toward Python. The `ask:` prefix works in any mode without changing your selection.

## Try these prompts

| Topic | Example in General Assistant |
| --- | --- |
| Science | Why does ice float on water? Explain it to a ten-year-old. |
| History | How did the printing press change education in Europe? |
| Geography | What makes a monsoon different from a typhoon? |
| Math | Show me how to find 15% of 840 using mental math. |
| Languages | Translate “I'll see you tomorrow” into Filipino. Give a casual version and a polite one. |
| Writing | Rewrite the paragraph below as a short, friendly email. |
| Study | Turn these notes into five practice questions with a separate answer key. |

For prompts that refer to text, press **Shift+Enter** and paste the material below the question. The field scrolls as you type.

## What works offline

PromptDock uses a local Qwen2.5-Coder model for general questions and Python. It can explain familiar topics and work with text you provide. It cannot browse the web, check live information, or perform actions in other apps. It can get facts, dates, and calculations wrong. Verify important answers against a reliable source.

No account, subscription, or API key is required. There is no daily question limit. Available memory and the model's context window limit how much it can process at once. Windows clipboard history or sync may retain copied answers.

## Adjust input transparency

Right-click the tray icon and open **Transparency**. Choose a preset to apply and save it immediately, or choose **Custom…**, enter a percentage in Settings, and click **Save**. The setting applies while typing too.

**0%** is fully opaque, **87%** is the default, and **96%** is the faintest setting. Choose a lower percentage to make the input easier to read.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+Alt+Space | Show or hide the input |
| Enter | Submit a question |
| Shift+Enter | Insert a new line |
| Ctrl+. | Cancel the current request |
| Esc | Hide the input |
| Ctrl+Alt+C | Copy the last answer again |

## Install on Windows

### Earlier single-file CPU installer

The full installer is a [GitHub release asset](https://github.com/nhickjonel-ctrl/PromptDock/releases/tag/offline-x64-2026-12-18). The smaller `PromptDockSetup.exe` in the repository requires the separate setup steps below.

To verify the download in PowerShell, run `Get-FileHash .\PromptDock-Offline-x64.exe -Algorithm SHA256`. The expected SHA-256 is `d609b2e6b83ca9e2bb39a78ac620cc719d1b8dc5745931dd2df33a7b653a7663`.

Copy `PromptDock-Offline-x64.exe` to a Windows 10 or 11 x64 PC. Close any running copy of PromptDock, double-click the installer and confirm the installation. Allow 2 GB of free space in addition to the installer. Setup checks the model, runs a short offline test and launches the app. Open **Answer mode → General Assistant** from the tray for everyday questions.

This edition bundles Python, the sandbox, a local reference index and the 1.5B CPU model. It works without a separate Python installation, dedicated GPU or internet connection. It uses the bundled CPU engine even if you previously installed the larger model. The installer is unsigned. Remove it through Windows Settings → Apps → Installed apps → PromptDock.

To build the offline edition on a provisioned development PC, run `build_offline.ps1` from this directory. It uses the packages and cached model from the standard setup below, retrieves license files and writes `dist\PromptDock-Offline-x64.exe`. The build runs the installer's `/verify` check in a temporary directory without installing the application.

### Alternative setup with two models and a separate Python installation

For a new Windows x64 installation, install Python 3.14 for your user with documentation in the default location. Allow at least 8 GB of free space.

1. Download and extract [PromptDock.zip](./PromptDock.zip).
2. Open Windows PowerShell in the extracted folder and run `.\InstallLocal.ps1` while connected to the internet. It downloads the models and runtime, verifies their hashes, installs Python dependencies, and builds the local documentation index.
3. Run `PromptDockSetup.exe` to install the app. The installer alone does not download the models.
4. Select **General Assistant** from the tray icon's **Answer mode** menu.

The app is unsigned and installs under `%LOCALAPPDATA%\Programs\PromptDock` without elevation.

## Python tools

General Assistant treats pasted code as text. To run Python, switch to **Automatic Detection** or **Output Only**. Other Python modes include **Answer Only**, **Full Python Code**, **Answer with Explanation**, and **Debug and Fix**.

- Automatic Detection routes runnable code to isolated execution and questions to the appropriate solver. A simple loop with entirely missing indentation can be repaired. Use explicit modes for ambiguous prompts.
- Output Only captures stdout, including line endings. A bare arithmetic expression is evaluated. Empty stdout produces (no output). Exceptions include captured error details. No interactive stdin is supplied. Use io.StringIO for example input.
- Answer Only returns a short response. Computable multiple-choice questions can be matched to options directly.
- Full Python Code returns source stripped of Markdown and formatted by Black. Ask for code explicitly when pasting a problem statement.
- Answer with Explanation uses model reasoning and supplies observed output when available.
- Debug and Fix requests corrected source. Describe intended behavior and include example inputs and expected outputs. The assistant can misunderstand ambiguous requirements.

Search the documentation index by typing docs: followed by terms, for example docs: heapq priority queue. This returns relevant excerpts on the clipboard. The index contains local Python documentation, installed package descriptions and algorithm notes. It is not exhaustive.

## Local engine

No cloud provider, subscription, account or user key is required. No daily or conversation count quota applies. Automatic processing uses direct execution first, then Smart or Deep Reasoning for longer or algorithmic problems. Lite, Standard and Pro keep their installed model across all processing settings. Only the alternative two-model setup can switch between 1.5B and 7B. Deep uses additional analysis and retry opportunities. GPU use depends on available NVIDIA Vulkan memory. A CPU model is available for recovery. Failure can trigger a retry. Cold model loading takes several seconds. The app releases idle workers after 90 seconds or sooner under memory pressure. PromptDock uses an ephemeral random loopback authentication token generated in memory for llama.cpp, with no account or external API. The app never uploads prompts. Windows clipboard history or cloud clipboard sync can copy results separately.

The WASI guest runs CPython 3.15.2 with a read-only standard library, no user directory mounts, no inherited environment, no host subprocess API or usable network socket. Each execution gets a fresh Wasmtime store, 96 MiB guest linear memory, a configurable 1–15 second timeout and 1 MiB per output stream. The outer worker is in a kill-on-close Windows job. Timeout applies to guest execution, not model loading. Total request watchdog is five minutes. The host parses source and formats code but never executes submitted code natively. These controls reduce risk and cannot guarantee protection against every runtime defect.

The model uses a 6,144-token context. Large model prompts are split and summarized. Summaries and compressed history may lose details. Large executable programs go directly to the guest. Very large submissions over 1.5 MB and incomplete model responses are rejected. Use smaller questions for long multi-file work. File handling, external libraries, subprocesses, true parallelism and OS-dependent programs may require code-only generation. Syntax and visible examples are checked when feasible. Independent hidden tests are part of evaluation, not available for arbitrary questions. Review generated code before running it.

## Build and removal

To build all three desktop editions on a provisioned development PC, run `.\build_offline.ps1 -Editions` in PowerShell. The script builds the three EXEs under `dist` and runs each with `/verify`. Verification downloads models when matching files are absent. To repeat the comparison, place the Lite GGUF in `dist`, keep the two original model files and runtimes in the standard local cache on the same drive, and run `python compare_models.py`. This replaces `results/desktop_models.json` with the new run.

Build from source with build.ps1. It uses the Windows .NET Framework 4.x C# compiler and embeds solver.py in the x64 executable. The taskbar uses an overlay. Windows does not provide a supported embedded input field. It may move above the bar if space is tight and can overlap icons on a crowded bar.

Exit via the tray before upgrading or removing. Use Windows Settings > Apps > Installed apps > PromptDock to uninstall. The uninstaller removes the application, user settings, startup value and shortcut. Remove %LOCALAPPDATA%\PromptDock\Local manually to reclaim the cached model and runtime files. Python and shared packages remain installed.

## Reproducing tests

See results/report.html and results/report.json. Keep supplied results intact. Use a fresh copy with a new results folder for an independent run. Start with python benchmark.py. It resumes by saved case ID. Run python evaluate.py for the HumanEval subset, MCQ and debug tasks. The initial results are from earlier builds and later evaluations repeat those tasks. Run python stress.py results/stress_final.jsonl, python extra.py, python recovery.py and python report.py for additional checks. The desktop harness moves the cursor, submits test prompts and replaces clipboard contents. Use it only in an idle, visible, empty PromptDock field with default hotkeys and auto-copy. The upgrade harness replaces installed binaries. The test generator uses native execution exclusively for its trusted library of templates. Never put external source text into its reference execution function.

## Sources

- [llama.cpp b6500](https://github.com/ggml-org/llama.cpp/releases/tag/b6500)
- [Qwen2.5-Coder 7B](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF) and [1.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF)
- [CPython WASI builds](https://github.com/brettcannon/cpython-wasi-build/releases/tag/v3.15.2) and [Wasmtime](https://github.com/bytecodealliance/wasmtime-py)
- [HumanEval](https://github.com/openai/human-eval) with license in HumanEval-LICENSE.txt
