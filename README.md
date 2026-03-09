# easy-shell

Natural language → Shell command. Single file, cross-platform.

## Usage

```bash
# Direct
python eshell.py "find all files larger than 100MB in current directory"

# Pipe input
cat error.log | python eshell.py "analyze errors"

# Combine
cat data.csv | python eshell.py "count lines and sort by second column"
```

Output a command and prompt for action:
```
  Get-ChildItem -Recurse | Where-Object { $_.Length -gt 100MB }

  [E]xecute  [C]opy  [A]bort:
```

- **E** — Execute the command directly
- **C** — Copy to clipboard
- **A** — Abort

## Configuration

Edit `config.json`:

```json
{
  "api_key": "sk-xxx",
  "api_base": "https://api.openai.com/v1",
  "model": "gpt-4o-mini"
}
```

Compatible with any OpenAI-compatible API (OpenAI, Azure, Ollama, vLLM, etc.).

## Alias Setup (Optional)

After setup, you can use `easy-shell "your prompt"` directly from any terminal.

### Windows CMD

Create a batch file `easy-shell.bat` in any directory that's in your `PATH` (e.g. `Python\Scripts`):

```bat
@echo off
python "D:\Project\Tools\easy-shell\eshell.py" %*
```

### Windows PowerShell

Add to your `$PROFILE` (run `echo $PROFILE` to find the path, create it with `New-Item -Path $PROFILE -ItemType File -Force` if it doesn't exist):

```powershell
function easy-shell { python D:\Project\Tools\easy-shell\eshell.py @args }
```

Then restart PowerShell or run `. $PROFILE` to apply.

> **Note:** The `.bat` method also works in PowerShell, so you can just use the CMD setup for both.

### Linux / macOS (Bash/Zsh)

Add to `~/.bashrc` or `~/.zshrc`:

```bash
alias easy-shell="python3 /path/to/eshell.py"
```

Then restart the terminal or run `source ~/.bashrc` (or `source ~/.zshrc`) to apply.

## Cross-Platform Support

| Platform | Shell | Command Style | Clipboard |
|---|---|---|---|
| Windows | PowerShell | PowerShell cmdlets | `clip` |
| Windows | CMD | DOS commands | `clip` |
| macOS | zsh/bash | Unix commands | `pbcopy` |
| Linux | bash/zsh/fish | Unix commands | `xclip` / `xsel` |

Automatically detects the current platform and shell, generates commands in the corresponding syntax.
