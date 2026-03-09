# easy-shell

自然语言 → Shell 命令。单文件，跨平台。

## 使用

```bash
# 直接用
python eshell.py "查找当前目录下所有大于100MB的文件"

# 管道输入
cat error.log | python eshell.py "分析错误原因"

# 组合
cat data.csv | python eshell.py "统计行数并按第二列排序"
```

输出命令后会提示：
```
  Get-ChildItem -Recurse | Where-Object { $_.Length -gt 100MB }

  [E]xecute  [C]opy  [A]bort:
```

- **E** — 直接执行
- **C** — 复制到剪贴板
- **A** — 放弃

## 配置

编辑 `config.json`：

```json
{
  "api_key": "sk-xxx",
  "api_base": "https://api.openai.com/v1",
  "model": "gpt-4o-mini"
}
```

支持任何 OpenAI 兼容 API（OpenAI、Azure、Ollama、vLLM 等）。

## 设置别名（可选）

设置后可在任意终端直接使用 `easy-shell "你的需求"`。

### Windows CMD

在 `PATH` 中的任意目录（如 `Python\Scripts`）下创建 `easy-shell.bat`：

```bat
@echo off
python "D:\Project\Tools\easy-shell\eshell.py" %*
```

### Windows PowerShell

在 `$PROFILE` 中添加（运行 `echo $PROFILE` 查看路径，若文件不存在先运行 `New-Item -Path $PROFILE -ItemType File -Force` 创建）：

```powershell
function easy-shell { python D:\Project\Tools\easy-shell\eshell.py @args }
```

然后重启 PowerShell，或运行 `. $PROFILE` 使其生效。

> **提示：** `.bat` 方式在 PowerShell 中同样有效，所以只配 CMD 的方式也能两边通用。

### Linux / macOS (Bash/Zsh)

在 `~/.bashrc` 或 `~/.zshrc` 中添加：

```bash
alias easy-shell="python3 /path/to/eshell.py"
```

然后重启终端，或运行 `source ~/.bashrc`（或 `source ~/.zshrc`）使其生效。

## 跨平台支持

| 平台 | Shell | 命令风格 | 剪贴板 |
|---|---|---|---|
| Windows | PowerShell | PowerShell cmdlets | `clip` |
| Windows | CMD | DOS commands | `clip` |
| macOS | zsh/bash | Unix commands | `pbcopy` |
| Linux | bash/zsh/fish | Unix commands | `xclip` / `xsel` |

自动检测当前平台和 Shell，生成对应语法的命令。
