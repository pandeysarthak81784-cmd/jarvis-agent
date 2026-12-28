import os, subprocess, shutil, glob, datetime, webbrowser, platform
import config

APP_MAP = {
    "chrome": "chrome", "google chrome": "chrome", "edge": "msedge", "microsoft edge": "msedge",
    "firefox": "firefox", "notepad": "notepad", "calculator": "calc", "calc": "calc",
    "paint": "mspaint", "explorer": "explorer", "file explorer": "explorer",
    "cmd": "cmd", "command prompt": "cmd", "powershell": "powershell",
    "task manager": "taskmgr", "control panel": "control", "settings": "start ms-settings:",
    "word": "winword", "excel": "excel", "vscode": "code", "vs code": "code",
    "visual studio code": "code", "spotify": "spotify", "whatsapp": "whatsapp",
    "telegram": "telegram", "vlc": "vlc",
}

def run_cmd(cmd_list, shell=False):
    try:
        subprocess.Popen(cmd_list if not shell else cmd_list, shell=shell)
        return True, "Done boss."
    except Exception as e:
        return False, f"Error: {e}"

def open_app(name):
    name_l = name.strip().lower()
    target = APP_MAP.get(name_l)
    if target:
        try:
            subprocess.Popen(target, shell=True)
            return True, f"{name} open kar diya boss."
        except Exception as e:
            return False, f"Open nahi ho paya: {e}"
    try:
        subprocess.Popen(name, shell=True)
        return True, f"{name} try kar raha hoon boss."
    except Exception as e:
        return False, f"{name} nahi mila: {e}"

def open_path(path):
    path = path.strip().strip('"').strip("'")
    if not os.path.exists(path):
        return False, f"Path nahi mila: {path}"
    try:
        os.startfile(path)
        return True, f"Open kar diya: {path}"
    except Exception as e:
        return False, f"Error: {e}"

def list_dir(path):
    path = path.strip().strip('"').strip("'") or os.getcwd()
    if not os.path.isdir(path):
        return False, f"Folder nahi mila: {path}"
    try:
        items = os.listdir(path)
        files = [x for x in items if os.path.isfile(os.path.join(path, x))]
        dirs = [x for x in items if os.path.isdir(os.path.join(path, x))]
        msg = f"{path} mein {len(dirs)} folders aur {len(files)} files hain."
        if items:
            msg += " Items: " + ", ".join(items[:15])
            if len(items) > 15:
                msg += f" ... aur {len(items)-15} more."
        return True, msg
    except Exception as e:
        return False, f"Error: {e}"

def create_file(path):
    path = path.strip().strip('"').strip("'")
    try:
        d = os.path.dirname(path)
        if d and not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            pass
        return True, f"File ban gayi: {path}"
    except Exception as e:
        return False, f"Error: {e}"

def create_folder(path):
    path = path.strip().strip('"').strip("'")
    try:
        os.makedirs(path, exist_ok=True)
        return True, f"Folder ban gaya: {path}"
    except Exception as e:
        return False, f"Error: {e}"

def delete_path(path):
    path = path.strip().strip('"').strip("'")
    if not os.path.exists(path):
        return False, f"Nahi mila: {path}"
    try:
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
        return True, f"Delete ho gaya: {path}"
    except Exception as e:
        return False, f"Error: {e}"

def copy_path(src, dst):
    src = src.strip().strip('"').strip("'")
    dst = dst.strip().strip('"').strip("'")
    try:
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
        return True, f"Copy ho gaya: {src} -> {dst}"
    except Exception as e:
        return False, f"Error: {e}"

def move_path(src, dst):
    src = src.strip().strip('"').strip("'")
    dst = dst.strip().strip('"').strip("'")
    try:
        shutil.move(src, dst)
        return True, f"Move ho gaya: {src} -> {dst}"
    except Exception as e:
        return False, f"Error: {e}"

def read_file(path, max_chars=2000):
    path = path.strip().strip('"').strip("'")
    if not os.path.isfile(path):
        return False, f"File nahi mili: {path}"
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(max_chars)
        return True, f"File content: {content}"
    except Exception as e:
        return False, f"Error: {e}"

def write_file(path, content):
    path = path.strip().strip('"').strip("'")
    try:
        d = os.path.dirname(path)
        if d and not os.path.exists(d):
            os.makedirs(d, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return True, f"File write ho gayi: {path}"
    except Exception as e:
        return False, f"Error: {e}"

def search_files(root, pattern):
    root = root.strip().strip('"').strip("'") or os.getcwd()
    matches = []
    try:
        for dirpath, _, files in os.walk(root):
            for fn in files:
                if pattern.lower() in fn.lower():
                    matches.append(os.path.join(dirpath, fn))
            if len(matches) > 50:
                break
    except Exception as e:
        return False, f"Error: {e}"
    if not matches:
        return True, f"'{pattern}' ke liye koi file nahi mili."
    return True, f"{len(matches)} files mili: " + ", ".join(matches[:10])

def system_info():
    import psutil, platform, socket
    vm = psutil.virtual_memory()
    du = psutil.disk_usage("C:\\")
    bat = psutil.sensors_battery()
    bat_str = f"{int(bat.percent)}%" if bat else "N/A"
    msg = (f"OS: {platform.system()} {platform.release()}. "
           f"CPU: {psutil.cpu_percent()}%. RAM: {vm.percent}% ({round(vm.used/1e9,1)}/{round(vm.total/1e9,1)} GB). "
           f"Disk: {du.percent}%. Battery: {bat_str}.")
    return True, msg

def volume_set(level):
    try:
        subprocess.run(["powershell", "-c",
                        f"(New-Object -ComObject WScript.Shell).SendKeys([char]174)"], shell=True)
        return True, "Volume adjust karne ki koshish ki boss."
    except Exception as e:
        return False, f"Error: {e}"

def shutdown_system():
    try:
        subprocess.run(["shutdown", "/s", "/t", "30"], shell=True)
        return True, "System 30 seconds mein shutdown hoga boss. Cancel karne ke liye 'cancel shutdown' bolo."
    except Exception as e:
        return False, f"Error: {e}"

def restart_system():
    try:
        subprocess.run(["shutdown", "/r", "/t", "30"], shell=True)
        return True, "System 30 seconds mein restart hoga boss."
    except Exception as e:
        return False, f"Error: {e}"

def cancel_shutdown():
    try:
        subprocess.run(["shutdown", "/a"], shell=True)
        return True, "Shutdown cancel ho gaya boss."
    except Exception as e:
        return False, f"Error: {e}"

def sleep_system():
    try:
        subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], shell=True)
        return True, "System sleep mode mein ja raha hai boss."
    except Exception as e:
        return False, f"Error: {e}"

def lock_system():
    try:
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], shell=True)
        return True, "System lock ho gaya boss."
    except Exception as e:
        return False, f"Error: {e}"

def screenshot(path=None):
    try:
        from PIL import ImageGrab
        if not path:
            path = os.path.join(config.DATA_DIR, f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        img = ImageGrab.grab()
        img.save(path)
        return True, f"Screenshot save hua: {path}"
    except Exception as e:
        return False, f"Error: {e}"

def list_processes():
    import psutil
    procs = []
    for p in psutil.process_iter(["name", "pid", "cpu_percent"]):
        try:
            procs.append(p.info)
        except Exception:
            pass
    procs.sort(key=lambda x: x.get("cpu_percent") or 0, reverse=True)
    top = procs[:10]
    msg = "Top processes: " + ", ".join(f"{p['name']}({p['pid']})" for p in top)
    return True, msg

def open_url(url):
    if not url.startswith("http"):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return True, f"URL open kar diya: {url}"
    except Exception as e:
        return False, f"Error: {e}"

def google_search(q):
    try:
        webbrowser.open(f"https://www.google.com/search?q={q.replace(' ', '+')}")
        return True, f"Google search: {q}"
    except Exception as e:
        return False, f"Error: {e}"

def help_text():
    return True, ("Commands: open <app>, open file/folder <path>, list <path>, create file/folder <path>, "
                 "delete <path>, copy <src> to <dst>, move <src> to <dst>, read <file>, write <file> <content>, "
                 "search files <root> <pattern>, system info, screenshot, volume, shutdown, restart, cancel shutdown, "
                 "sleep, lock, processes, open url <url>, search <query>, help, exit/uninstall.")

def parse_command(text):
    if not text:
        return False, "Kuch suna nahi boss."
    t = text.strip()
    low = t.lower()
    if low in ("exit", "quit", "bye", "band karo", "close"):
        return "EXIT", "Bye boss. Jarvis band ho raha hai."
    if low in ("help", "madad", "commands"):
        return "HELP", help_text()[1]
    if low in ("system info", "system status", "status", "info"):
        return "INFO", system_info()[1]
    if low.startswith("screenshot"):
        parts = t.split(None, 1)
        path = parts[1].strip() if len(parts) > 1 else None
        ok, msg = screenshot(path)
        return "SCREENSHOT", msg
    if low.startswith("open app ") or low.startswith("open "):
        rest = t[5:].strip() if low.startswith("open ") else t[9:].strip()
        rl = rest.lower()
        if rl.startswith("file ") or rl.startswith("folder "):
            p = rest.split(None, 1)[1].strip() if " " in rest else ""
            ok, msg = open_path(p)
            return "OPENPATH", msg
        if rl.startswith("url "):
            u = rest.split(None, 1)[1].strip() if " " in rest else ""
            ok, msg = open_url(u)
            return "OPENURL", msg
        ok, msg = open_app(rest)
        return "OPENAPP", msg
    if low.startswith("open file ") or low.startswith("open folder "):
        p = t.split(None, 2)[2].strip() if len(t.split(None,2))>2 else ""
        ok, msg = open_path(p)
        return "OPENPATH", msg
    if low.startswith("list ") or low == "list":
        parts = t.split(None, 1)
        p = parts[1].strip() if len(parts) > 1 else ""
        ok, msg = list_dir(p)
        return "LIST", msg
    if low.startswith("create file "):
        p = t[12:].strip()
        ok, msg = create_file(p)
        return "CREATEFILE", msg
    if low.startswith("create folder ") or low.startswith("mkdir "):
        p = t.split(None, 2)[2].strip() if low.startswith("create") else t.split(None,1)[1].strip()
        ok, msg = create_folder(p)
        return "CREATEFOLDER", msg
    if low.startswith("delete ") or low.startswith("remove "):
        p = t.split(None, 1)[1].strip()
        ok, msg = delete_path(p)
        return "DELETE", msg
    if low.startswith("copy "):
        rest = t[5:].strip()
        if " to " in rest.lower():
            idx = rest.lower().find(" to ")
            src = rest[:idx].strip()
            dst = rest[idx+4:].strip()
        else:
            parts = rest.split()
            if len(parts) >= 2:
                src, dst = parts[0], parts[1]
            else:
                return False, "Usage: copy <src> to <dst>"
        ok, msg = copy_path(src, dst)
        return "COPY", msg
    if low.startswith("move ") or low.startswith("rename "):
        rest = t.split(None, 1)[1].strip()
        if " to " in rest.lower():
            idx = rest.lower().find(" to ")
            src = rest[:idx].strip()
            dst = rest[idx+4:].strip()
        else:
            parts = rest.split()
            if len(parts) >= 2:
                src, dst = parts[0], parts[1]
            else:
                return False, "Usage: move <src> to <dst>"
        ok, msg = move_path(src, dst)
        return "MOVE", msg
    if low.startswith("read ") or low.startswith("cat "):
        p = t.split(None, 1)[1].strip()
        ok, msg = read_file(p)
        return "READ", msg
    if low.startswith("write "):
        parts = t.split(None, 2)
        if len(parts) < 3:
            return False, "Usage: write <path> <content>"
        ok, msg = write_file(parts[1], parts[2])
        return "WRITE", msg
    if low.startswith("search files ") or low.startswith("find files "):
        rest = t.split(None, 2)
        if len(rest) == 3:
            root, pattern = rest[1], rest[2]
        elif len(rest) == 2:
            root, pattern = ".", rest[1]
        else:
            return False, "Usage: search files <root> <pattern>"
        ok, msg = search_files(root, pattern)
        return "SEARCHFILES", msg
    if low in ("processes", "process list", "top processes", "tasks"):
        ok, msg = list_processes()
        return "PROCS", msg
    if low.startswith("open url ") or low.startswith("browse "):
        u = t.split(None, 2)[2].strip() if len(t.split(None,2))>2 else t.split(None,1)[1].strip()
        ok, msg = open_url(u)
        return "OPENURL", msg
    if low.startswith("search ") or low.startswith("google "):
        q = t.split(None, 1)[1].strip()
        ok, msg = google_search(q)
        return "SEARCH", msg
    if low in ("shutdown", "shut down", "power off"):
        ok, msg = shutdown_system()
        return "SHUTDOWN", msg
    if low in ("restart", "reboot"):
        ok, msg = restart_system()
        return "RESTART", msg
    if low in ("cancel shutdown", "cancel restart"):
        ok, msg = cancel_shutdown()
        return "CANCELSD", msg
    if low in ("sleep", "hibernate"):
        ok, msg = sleep_system()
        return "SLEEP", msg
    if low in ("lock", "lock screen", "lock pc"):
        ok, msg = lock_system()
        return "LOCK", msg
    if low.startswith("volume "):
        arg = low.split(None, 1)[1].strip()
        if arg in ("up", "increase"):
            try:
                import subprocess as sp
                sp.run(["powershell", "-c", "1..5 | % { (New-Object -ComObject WScript.Shell).SendKeys([char]175) }"], shell=True)
                return "VOL", "Volume up kar diya boss."
            except Exception as e:
                return False, str(e)
        if arg in ("down", "decrease"):
            try:
                import subprocess as sp
                sp.run(["powershell", "-c", "1..5 | % { (New-Object -ComObject WScript.Shell).SendKeys([char]174) }"], shell=True)
                return "VOL", "Volume down kar diya boss."
            except Exception as e:
                return False, str(e)
        if arg in ("mute", "unmute"):
            try:
                import subprocess as sp
                sp.run(["powershell", "-c", "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"], shell=True)
                return "VOL", "Mute toggle kar diya boss."
            except Exception as e:
                return False, str(e)
        return False, "Volume: up/down/mute."
    if low in ("uninstall", "self destruct", "remove agent", "delete agent"):
        return "UNINSTALL", "UNINSTALL"
    ok, msg = open_app(t)
    if ok:
        return "OPENAPP", msg
    return "UNKNOWN", f"Samjha nahi boss: '{t}'. 'help' bolo commands dekhne ke liye."
