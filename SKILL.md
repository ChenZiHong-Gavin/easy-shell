---
name: easy-shell
description: "将自然语言需求转换为可执行的 Shell 命令。跨平台支持 Windows (PowerShell/CMD)、Linux (bash/zsh)、macOS (zsh/bash)。用户描述想做什么，工具调用 LLM 返回对应命令，可直接执行或复制。"
metadata:
  {
    "copaw":
      {
        "emoji": "🐚",
        "requires": { "python_package": "openai>=1.0" }
      }
  }
---

# easy-shell — 自然语言转 Shell 命令

## 何时使用

- 用户不确定某个操作对应的 shell 命令
- 用户描述了一个需求，希望得到可直接执行的命令
- 用户需要针对特定平台（Windows/Linux/macOS）的命令语法

## 文件位置

```
D:\Project\Tools\easy-shell\
├── eshell.py          # 主程序
├── config.json        # API 配置（api_key, api_base, model）
├── requirements.txt   # 依赖：openai>=1.0
├── README.md          # 英文文档
└── README_zh.md       # 中文文档
```

## 使用方式

### 命令行直接调用

```bash
python D:\Project\Tools\easy-shell\eshell.py "查找大于100MB的文件"
```

### 通过别名调用（需提前配置）

```bash
easy-shell "查找大于100MB的文件"
```

### 管道输入

```bash
cat error.log | easy-shell "分析错误原因"
```

## 交互流程

```
  Get-ChildItem -Recurse | Where-Object { $_.Length -gt 100MB }

  [E]xecute  [C]opy  [A]bort:
```

- **E** — 直接执行命令
- **C** — 复制到剪贴板
- **A** — 放弃

## 配置

`config.json` 格式：

```json
{
  "api_key": "sk-xxx",
  "api_base": "https://api.openai.com/v1",
  "model": "gpt-4o-mini"
}
```

支持任何 OpenAI 兼容 API。

## 跨平台适配

工具自动检测当前 OS 和 Shell，生成对应语法的命令：

| 平台 | Shell | 命令风格 |
|---|---|---|
| Windows | PowerShell | PowerShell cmdlets |
| Windows | CMD | DOS commands |
| macOS | zsh/bash | Unix commands |
| Linux | bash/zsh/fish | Unix commands |

## 别名配置

### Windows CMD

在 PATH 目录下创建 `easy-shell.bat`：

```bat
@echo off
python "D:\Project\Tools\easy-shell\eshell.py" %*
```

### Windows PowerShell

在 `$PROFILE` 中添加：

```powershell
function easy-shell { python D:\Project\Tools\easy-shell\eshell.py @args }
```

### Linux / macOS

在 `~/.bashrc` 或 `~/.zshrc` 中添加：

```bash
alias easy-shell="python3 /path/to/eshell.py"
```
