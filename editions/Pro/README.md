# PromptDock Pro | Qwen2.5-Coder 7B

[Download PromptDock-Pro-x64.exe](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Pro-x64.exe) · [Compare editions](../../README.md#choose-your-desktop-edition)

Choose Pro for more demanding explanations, multi-step questions and Python help. It correctly calculated 680 pesos after a 15% discount on 800 pesos. It still got the weekday and two Python outputs wrong. CPU-only answers can take noticeably longer.

## Desktop recommendation

Windows 10 or 11 x64, 16 GB or more RAM, recent six-core CPU, preferably NVIDIA graphics with 6 GB or more VRAM. Allow 6 GB free beyond setup files. The model weighs 4.68 GB. These are suggested specs. Performance depends on other open apps and available memory.

## Install

1. Exit PromptDock from its tray menu. Installing Pro replaces the current edition and keeps saved settings.
2. Run the unsigned EXE. Setup downloads the model from Hugging Face, checks its SHA-256 and tests the engine before launch. Python is included.
3. For everyday questions, right-click the tray icon and choose **Answer mode → General Assistant**. Press **Ctrl+Alt+Space**, type a question, press **Enter**, then paste with **Ctrl+V**.

For an offline PC, download the [matching model](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf?download=true) elsewhere. Put `qwen2.5-coder-7b-instruct-q4_k_m.gguf` beside the EXE and copy both files to the target PC. Keep the model filename unchanged. After setup the installed app runs offline.

## Measured results

| Exact answers | CPU median | NVIDIA median |
| --- | --- | --- |
| 8/12 | 4.29 s | 0.17 s |

These are short prompts after warm-up on an i5-12450H laptop with 16 GB RAM and RTX 4050 graphics. [Read the test details](../../README.md#model-comparison) and [inspect the answers](../../results/desktop_models.json). For exact Python output, use **Output Only** to run code in the sandbox.

## Verify the installer

Run `Get-FileHash .\PromptDock-Pro-x64.exe -Algorithm SHA256` in PowerShell and compare it with the following value.

```text
bed9843b835d8e64952b2b25e38fbbc9da2cff18f460c521539e067eeade3152
```
