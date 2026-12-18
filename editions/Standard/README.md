# PromptDock Standard | Qwen2.5-Coder 1.5B

[Download PromptDock-Standard-x64.exe](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Standard-x64.exe) · [Compare editions](../../README.md#choose-your-desktop-edition)

Start here for everyday questions, short summaries and small Python snippets. Standard correctly evaluated integer division in our test where Lite missed it. It still struggled with string slicing and time conversion.

## Desktop recommendation

Windows 10 or 11 x64, 8 GB or more RAM, recent quad-core CPU, optional NVIDIA GPU. Allow 2 GB free beyond setup files. The model weighs 1.12 GB. These are suggested specs. Performance depends on other open apps and available memory.

## Install

1. Exit PromptDock from its tray menu. Installing Standard replaces the current edition and keeps saved settings.
2. Run the unsigned EXE. Setup downloads the model from Hugging Face, checks its SHA-256 and tests the engine before launch. Python is included.
3. For everyday questions, right-click the tray icon and choose **Answer mode → General Assistant**. Press **Ctrl+Alt+Space**, type a question, press **Enter**, then paste with **Ctrl+V**.

For an offline PC, download the [matching model](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF/resolve/main/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf?download=true) elsewhere. Put `qwen2.5-coder-1.5b-instruct-q4_k_m.gguf` beside the EXE and copy both files to the target PC. Keep the model filename unchanged. After setup the installed app runs offline.

## Measured results

| Exact answers | CPU median | NVIDIA median |
| --- | --- | --- |
| 5/12 | 0.84 s | 0.045 s |

These are short prompts after warm-up on an i5-12450H laptop with 16 GB RAM and RTX 4050 graphics. [Read the test details](../../README.md#model-comparison) and [inspect the answers](../../results/desktop_models.json). For exact Python output, use **Output Only** to run code in the sandbox.

## Verify the installer

Run `Get-FileHash .\PromptDock-Standard-x64.exe -Algorithm SHA256` in PowerShell and compare it with the following value.

```text
a1b0b8e5ae68c4a4fbe2092e09d2442843ad2a0f90d37e8ddc72927b6af3b548
```
