# PromptDock Lite | Qwen2.5-Coder 0.5B

[Download PromptDock-Lite-x64.exe](https://github.com/nhickjonel-ctrl/PromptDock/releases/download/desktop-model-editions-v1/PromptDock-Lite-x64.exe) · [Compare editions](../../README.md#choose-your-desktop-edition)

Choose Lite when memory is tight. Try simple definitions, short rewrites and single facts. It named Tokyo, Mars and iron correctly. It missed the discounted price and the number of minutes in two and a half hours.

## Desktop recommendation

Windows 10 or 11 x64, 4–8 GB RAM, older dual-core CPU, no dedicated GPU. Allow 1 GB free beyond setup files. The model weighs 491 MB. These are suggested specs. Performance depends on other open apps and available memory.

## Install

1. Exit PromptDock from its tray menu. Installing Lite replaces the current edition and keeps saved settings.
2. Run the unsigned EXE. Setup downloads the model from Hugging Face, checks its SHA-256 and tests the engine before launch. Python is included.
3. For everyday questions, right-click the tray icon and choose **Answer mode → General Assistant**. Press **Ctrl+Alt+Space**, type a question, press **Enter**, then paste with **Ctrl+V**.

For an offline PC, download the [matching model](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/resolve/main/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf?download=true) elsewhere. Put `qwen2.5-coder-0.5b-instruct-q4_k_m.gguf` beside the EXE and copy both files to the target PC. Keep the model filename unchanged. After setup the installed app runs offline.

## Measured results

| Exact answers | CPU median | NVIDIA median |
| --- | --- | --- |
| 4/12 | 0.44 s | CPU only |

These are short prompts after warm-up on an i5-12450H laptop with 16 GB RAM and RTX 4050 graphics. [Read the test details](../../README.md#model-comparison) and [inspect the answers](../../results/desktop_models.json). For exact Python output, use **Output Only** to run code in the sandbox.

## Verify the installer

Run `Get-FileHash .\PromptDock-Lite-x64.exe -Algorithm SHA256` in PowerShell and compare it with the following value.

```text
7799dff32bc4c4504eec065f08f63c79bca3401293f119520c14875ce9ae6ce9
```
