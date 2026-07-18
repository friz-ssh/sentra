import psutil
import os
import glob
import time
import platform
import datetime
from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

def get_cpu_temp():
    try:
        thermal_zones = glob.glob('/sys/class/thermal/thermal_zone*')
        highest_temp = 0.0

        for zone in thermal_zones:
            with open(os.path.join(zone, 'type'), 'r') as f:
                sensor_name = f.read().strip()

            if sensor_name in ['x86_pkg_temp', 'TCPU', 'TCPU_PCI']:
                with open(os.path.join(zone, 'temp'), 'r') as f:
                    temp = int(f.read().strip()) / 1000.0
                    if temp > highest_temp:
                        highest_temp = temp
        return highest_temp
    except Exception:
        return 0.0

def generate_dashboard():
    ascii_logo = r"""
 ______     ______     __   __     ______   ______     ______
/\  ___\   /\  ___\   /\ "-.\ \   /\__  _\ /\  == \   /\  __ \
\ \___  \  \ \  __\   \ \ \-.  \  \/_/\ \/ \ \  __<   \ \  __ \
 \/\_____\  \ \_____\  \ \_\\"\_\    \ \_\  \ \_\ \_\  \ \_\ \_\
  \/_____/   \/_____/   \/_/ \/_/     \/_/   \/_/ /_/   \/_/\/_/

    """
    logo_text = Text(ascii_logo, style="bold bright_white")

    stats = Table(box=None, show_header=False, pad_edge=False)
    stats.add_column("Key", style="bold white", width=15)
    stats.add_column("Value", style="bold white")

    user = os.getenv('USER', 'user')
    host = platform.node()
    stats.add_row(f"[bold cyan]{user}@{host}[/]", "")
    stats.add_row("---------------", "---------------")

    stats.add_row("OS", f"{platform.system()} {platform.release()}")

    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.datetime.now() - boot_time
    uptime_str = str(uptime).split('.')[0]
    stats.add_row("Uptime", uptime_str)

    cores = psutil.cpu_count(logical=False)
    threads = psutil.cpu_count(logical=True)
    stats.add_row("CPU Info", f"{cores} Cores / {threads} Threads")
    stats.add_row("", "")

    cpu = psutil.cpu_percent()
    cpu_color = "green" if cpu < 50 else ("yellow" if cpu < 80 else "red")
    stats.add_row("CPU Load", f"[{cpu_color}]{cpu}%[/{cpu_color}]")

    ram = psutil.virtual_memory()
    ram_used = ram.used / (1024**3)
    ram_tot = ram.total / (1024**3)
    ram_color = "green" if ram.percent < 70 else ("yellow" if ram.percent < 90 else "red")
    stats.add_row("Memory", f"[{ram_color}]{ram_used:.1f} GB / {ram_tot:.1f} GB[/{ram_color}]")

    temp = get_cpu_temp()
    temp_color = "green" if temp < 60 else ("yellow" if temp < 80 else "red")
    stats.add_row("Temperature", f"[{temp_color}]{temp}°C[/{temp_color}]")


    layout = Table.grid(padding=1)
    layout.add_column("Content", justify="left")
    layout.add_row(logo_text)
    layout.add_row(stats)


    return Panel(layout, title="[bold white] Sentra System Monitor [/bold white]", expand=False, border_style="cyan")

if __name__ == "__main__":
    try:
        with Live(generate_dashboard(), refresh_per_second=1) as live:
            while True:
                time.sleep(1)
                live.update(generate_dashboard())
    except KeyboardInterrupt:
        print("\nSentra has stopped running.")