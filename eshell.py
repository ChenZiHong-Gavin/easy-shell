#!/usr/bin/env python3
"""
easy-shell — Natural language to shell command, powered by LLM.
Single-file, cross-platform (Windows/Linux/macOS).
"""

import json
import os
import platform
import shutil
import subprocess
import sys

# ─── Config ───────────────────────────────────────────────────────────

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_config():
    if not os.path.exists(CONFIG_PATH):
        print(f"[Error] Config not found: {CONFIG_PATH}")
        print('Create it with: {{"api_key": "sk-xxx", "api_base": "https://api.openai.com/v1", "model": "gpt-4o-mini"}}')
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ─── Platform Detection ──────────────────────────────────────────────

def detect_os():
    s = platform.system()
    if s == "Windows":
        return f"Windows {platform.version()}"
    elif s == "Darwin":
        return f"macOS {platform.mac_ver()[0]}"
    else:
        # Linux — try to get distro info
        try:
            with open("/etc/os-release") as f:
                lines = {k: v.strip('"') for line in f if "=" in line for k, v in [line.strip().split("=", 1)]}
                return f"Linux ({lines.get('PRETTY_NAME', 'Unknown')})"
        except Exception:
            return f"Linux {platform.release()}"


def detect_shell():
    s = platform.system()
    if s == "Windows":
        # Check if running inside PowerShell
        if os.environ.get("PSModulePath"):
            return "PowerShell"
        return "CMD"
    else:
        shell = os.environ.get("SHELL", "/bin/sh")
        return os.path.basename(shell)  # bash, zsh, fish, etc.


# ─── LLM Call ─────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a shell command generator.
OS: {os_name}
Shell: {shell_name}

Rules:
- Output ONLY the command, nothing else
- No explanations, no markdown, no code fences, no comments
- The command must be directly executable in the user's shell
- If multiple commands are needed, chain them with the appropriate operator for the target shell
- Use the correct syntax for the detected OS and shell"""


def call_llm(prompt, config):
    from openai import OpenAI

    os_name = detect_os()
    shell_name = detect_shell()
    system = SYSTEM_PROMPT.format(os_name=os_name, shell_name=shell_name)

    client = OpenAI(api_key=config["api_key"], base_url=config["api_base"])
    resp = client.chat.completions.create(
        model=config["model"],
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )
    return resp.choices[0].message.content.strip()


# ─── Actions ──────────────────────────────────────────────────────────

def copy_to_clipboard(text):
    s = platform.system()
    try:
        if s == "Windows":
            subprocess.run("clip", input=text.encode("utf-16le"), check=True)
        elif s == "Darwin":
            subprocess.run("pbcopy", input=text.encode(), check=True)
        else:
            # Linux — try xclip, then xsel
            if shutil.which("xclip"):
                subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode(), check=True)
            elif shutil.which("xsel"):
                subprocess.run(["xsel", "--clipboard", "--input"], input=text.encode(), check=True)
            else:
                print("  (No clipboard tool found. Install xclip or xsel.)")
                return False
        return True
    except Exception as e:
        print(f"  (Copy failed: {e})")
        return False


def execute_command(cmd):
    s = platform.system()
    if s == "Windows":
        if detect_shell() == "PowerShell":
            subprocess.run(["powershell", "-NoProfile", "-Command", cmd])
        else:
            subprocess.run(cmd, shell=True)
    else:
        shell = os.environ.get("SHELL", "/bin/sh")
        subprocess.run([shell, "-c", cmd])


# ─── Colors ───────────────────────────────────────────────────────────

def _supports_color():
    if os.environ.get("NO_COLOR"):
        return False
    if platform.system() == "Windows":
        # Enable ANSI on Windows 10+
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

_COLOR = _supports_color()

def _c(code, text):
    return f"\033[{code}m{text}\033[0m" if _COLOR else text

def green(t):  return _c("32", t)
def yellow(t): return _c("33", t)
def red(t):    return _c("31", t)
def cyan(t):   return _c("36", t)
def bold(t):   return _c("1", t)


# ─── Main ─────────────────────────────────────────────────────────────

def main():
    # Collect prompt: args + stdin
    parts = []

    # stdin (piped input)
    if not sys.stdin.isatty():
        stdin_data = sys.stdin.read().strip()
        if stdin_data:
            parts.append(stdin_data)

    # command line args
    if len(sys.argv) > 1:
        parts.append(" ".join(sys.argv[1:]))

    if not parts:
        print("Usage: easy-shell <prompt>")
        print('  Example: easy-shell "list all files larger than 100MB"')
        print('  Pipe:    cat log.txt | easy-shell "find errors"')
        sys.exit(0)

    prompt = "\n\n".join(parts)
    config = load_config()

    # Call LLM
    try:
        cmd = call_llm(prompt, config)
    except Exception as e:
        print(f"[{red('Error')}] LLM call failed: {e}")
        sys.exit(1)

    # Display
    print(f"\n  {cyan(cmd)}\n")

    # Interactive choice
    prompt_str = f"  [{green('E')}]xecute  [{yellow('C')}]opy  [{red('A')}]bort: "
    while True:
        try:
            choice = input(prompt_str).strip().lower()
        except (KeyboardInterrupt, EOFError):
            print()
            break

        if choice in ("e", "execute"):
            print()
            execute_command(cmd)
            break
        elif choice in ("c", "copy"):
            if copy_to_clipboard(cmd):
                print(f"  {green('✓')} Copied to clipboard.")
            break
        elif choice in ("a", "abort", ""):
            break
        else:
            continue


if __name__ == "__main__":
    main()
