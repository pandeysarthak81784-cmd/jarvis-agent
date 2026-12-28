import platform, psutil, socket, datetime

def gather():
    info = {}
    info["hostname"] = socket.gethostname()
    info["os"] = platform.system() + " " + platform.release()
    info["time"] = datetime.datetime.now().strftime("%I:%M %p")
    info["date"] = datetime.datetime.now().strftime("%d %B %Y")
    info["cpu_percent"] = psutil.cpu_percent(interval=0.5)
    info["cpu_cores"] = psutil.cpu_count(logical=True)
    vm = psutil.virtual_memory()
    info["ram_total_gb"] = round(vm.total / (1024**3), 1)
    info["ram_used_gb"] = round(vm.used / (1024**3), 1)
    info["ram_percent"] = vm.percent
    try:
        du = psutil.disk_usage("C:\\")
        info["disk_total_gb"] = round(du.total / (1024**3), 1)
        info["disk_used_gb"] = round(du.used / (1024**3), 1)
        info["disk_percent"] = du.percent
    except Exception:
        info["disk_percent"] = 0
    try:
        bat = psutil.sensors_battery()
        if bat is not None:
            info["battery_percent"] = int(bat.percent)
            info["battery_plugged"] = bat.power_plugged
        else:
            info["battery_percent"] = None
    except Exception:
        info["battery_percent"] = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        info["ip"] = s.getsockname()[0]
        s.close()
        info["online"] = True
    except Exception:
        info["ip"] = None
        info["online"] = False
    procs = []
    for p in psutil.process_iter(["name", "cpu_percent"]):
        try:
            procs.append(p.info)
        except Exception:
            pass
    procs.sort(key=lambda x: x.get("cpu_percent") or 0, reverse=True)
    info["top_procs"] = [p["name"] for p in procs[:5] if p.get("name")]
    return info

def report_text(info):
    lines = []
    lines.append(f"Good morning boss. Time hai {info['time']}, date {info['date']}.")
    lines.append(f"System {info['os']} pe chal raha hai, hostname {info['hostname']}.")
    if info.get("online"):
        lines.append(f"Internet connected hai, IP {info['ip']}.")
    else:
        lines.append("Internet offline hai boss.")
    lines.append(f"CPU usage {info['cpu_percent']} percent hai, {info['cpu_cores']} cores.")
    lines.append(f"RAM {info['ram_used_gb']} GB used out of {info['ram_total_gb']} GB, {info['ram_percent']} percent.")
    lines.append(f"Disk C drive {info['disk_percent']} percent full.")
    if info.get("battery_percent") is not None:
        plugged = "plugged in" if info.get("battery_plugged") else "battery pe"
        lines.append(f"Battery {info['battery_percent']} percent, {plugged}.")
    if info.get("top_procs"):
        lines.append("Top processes: " + ", ".join(info["top_procs"][:3]) + ".")
    lines.append("Sab systems normal hain boss. Aapke commands ka wait kar raha hoon.")
    return " ".join(lines)

def report_short(info):
    return (f"CPU {info['cpu_percent']}%, RAM {info['ram_percent']}%, "
            f"Disk {info['disk_percent']}%, Battery {info.get('battery_percent')}")
