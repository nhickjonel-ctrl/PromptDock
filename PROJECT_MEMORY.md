# PromptDock project memory

## Continuing in a new chat

Open this workspace and read this file, README.md and the current source before changing anything. The user wants continuity across chats. A new chat needs access to these files. This is a project snapshot, not a live record of the laptop.

Workspace on the original laptop

    C:\Users\nhick\OneDrive\Documents\Taskbar

## User preferences

- For every PromptDock update, create a fresh descriptive Git branch from the latest project work, update README.md to match, push the branch to nhickjonel-ctrl/PromptDock and verify the remote commit. Leave earlier branches intact. Link large installers from the README using GitHub Releases.

- Keep the app offline after installation, with no account, cloud fallback, subscription, user API key or daily question quota. Hardware, context size and execution time still constrain requests.
- Keep the input very discreet even while typing. The default is 87% transparency and 184 by 28 logical pixels. Keep long pasted problems inside the fixed-height field with scrolling. Preserve newlines and indentation.
- Place the clickable overlay in the Windows 11 taskbar row just left of the tray. Windows does not expose a supported embedded text field. Avoid Explorer injection and keep system controls accessible.
- Copy the complete answer automatically without showing it on screen. Python answers should be runnable, correctly indented and free of Markdown fences. Add short explanatory comments to code lines where safe.
- Python stays the default. General Assistant and the one-shot ask: prefix use the existing offline model without Python execution. Explicit explanation and repair prompts take priority over fenced snippets. Rebuild and install to activate changes in the tray.

## Operation

The tray Transparency submenu shows the saved percentage and applies presets immediately. Custom opens Settings at the transparency field. The range is 0–96% with 87% as the default.

Ctrl+Alt+Space toggles the input. Enter, Py and the arrow submit in the selected mode. Shift+Enter inserts a newline. Escape hides the field. Ctrl+. cancels. Ctrl+Alt+C copies the last answer again. Right-click the tray icon for settings.

Automatic Detection is the default. Other modes are Output Only, Answer Only, Full Python Code, Answer with Explanation, and Debug and Fix. Processing choices are Automatic, Fast, Smart and Deep Reasoning.

## Implementation and deployment

- Desktop editions use build_offline.ps1 -Editions. Lite, Standard and Pro each install one model (0.5B CPU, 1.5B or 7B with optional NVIDIA Vulkan). Setup verifies a matching GGUF beside the EXE or downloads it. See editions/*/README.md and results/desktop_models.json. These installers replace one another. Keep their links and hashes current in future releases.

- For a single offline installer, build_offline.ps1 packages the private Python and CPU-only 1.5B engine in dist/PromptDock-Offline-x64.exe. The dist directory is excluded from Git. Run the EXE with /verify to test extraction and offline inference without installing. The app prefers the bundled Engine directory when present. The smaller PromptDockSetup.exe still needs separately provisioned dependencies on a fresh PC.

- Desk.cs handles WinForms, tray commands, settings, shortcuts, position and clipboard. Offline.cs manages the worker process, timeouts and cleanup. solver.py handles routing, local inference, documentation retrieval, Python execution, code checks and comments.
- Run build.ps1 from the workspace. It embeds solver.py into the x64 PromptDock.exe and embeds that executable into PromptDockSetup.exe using Setup.cs. Rebuild after editing Python. Codex.cs and Local.cs are historical files excluded from the current build.
- The installed executable lives at %LOCALAPPDATA%\Programs\PromptDock\PromptDock.exe. Building alone leaves the installed copy unchanged. Preserve the user's draft and settings during updates. Windows startup was enabled at last verification.
- Data lives in %LOCALAPPDATA%\PromptDock. Local contains model weights, llama.cpp and the WASI runtime. InstallLocal.ps1 provisions dependencies. knowledge.py builds knowledge.sqlite. The installer alone does not download the models. See README.md for prerequisites and removal.
- Original hardware was an Intel i5-12450H, 16 GB RAM and NVIDIA RTX 4050 Laptop with 6 GB VRAM. Qwen2.5-Coder Instruct 7B Q4_K_M runs through llama.cpp on Vulkan when resources allow. The 1.5B model and CPU path provide fallbacks. A temporary loopback service handles inference.
- Keep submitted and generated code isolated in CPython WASI via Wasmtime. The host Python 3.14 worker parses and formats source. Never execute user or model code directly on the host. Preserve guest memory and time limits, read-only standard library and network and subprocess restrictions.

## Regression checks and limitations

- Pasting an existing while loop should copy its output. Asking to write that loop should copy commented Python. Test nested indentation, long paste, click focus, cancellation and clipboard contention.
- A narrative about a college instructor automating grades previously returned a lone A or B. The latest fix routes automation scenarios to code generation and requests missing percentage weights interactively. grade_test.py contains the original example. A live check returned 85.00 for scores 80, 90, 70, 95 weighted 10%, 20%, 30%, 40%, and rejected an invalid weight total.
- See results/report.html, results/report.json, results/results.csv and results/failures.json. The original sequential backend run passed 10,000 deterministic execution and security cases. The separate repeated model evaluation passed 54 of 60. Two of six failures passed targeted rechecks. Four remained unresolved. These are historical scores from multiple builds. The later grading and inline-comment changes received targeted tests.
- Physical network disconnection, sleep and wake, a real Explorer restart and forced VRAM exhaustion were not verified. Code verification cannot guarantee logical correctness.
- Test scripts can replace clipboard contents, send keystrokes or overwrite installed binaries. Read them before use. Preserve historical results and use a fresh results directory for a new benchmark. Existing result files can trigger resume behavior.

Update this file when the architecture, deployment, user preferences or verified limitations change. Keep credentials, clipboard contents and private drafts out of it.
