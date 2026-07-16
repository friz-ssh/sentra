import psutil
import os
import glob
import time
from rich.live import Live
from rich.table import Table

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

def dashboard():
    table = Table(title="[bold cyan]SENTRA[/bold cyan]", expand=False)

    table.add_column("Metric", style="bold white", width=15)
    table.add_column("Value", style="bold blue", justify="right", width=20)
    table.add_column("Status", justify="center", width=15)

    cpu = psutil.cpu_percent()
    if cpu < 50:
        cpu_status = "[green]Normal[/]"
    elif cpu < 80:
        cpu_status = "[yellow]Heavy[/]"
    else:
        cpu_status = "[bold red]Max Load[/]"

    table.add_row("CPU Usage", f"{cpu}%", cpu_status)

    ram = psutil.virtual_memory()
    ram_used = ram.used / (1024**3)
    ram_tot = ram.total / (1024**3)
    if ram.percent < 70:
        ram_status = "[green]Normal[/]"
    elif ram.percent < 90:
        ram_status = "[yellow]Warning[/]"
    else:
        ram_status = "[bold red]Critical[/]"

    table.add_row("RAM Usage", f"{ram_used:.1f} / {ram_tot:.1f} GB", ram_status)

    temp = get_cpu_temp()
    if temp < 60:
        temp_status = "[green]Cool[/]"
    elif temp < 80:
        temp_status = "[yellow]Warm[/]"
    else:
        temp_status = "[bold red]OVERHEAT[/]"

    table.add_row("Temperature", f"{temp}°C", temp_status)

    return table

if __name__ == "__main__":
    try:
        with Live(dashboard(), refresh_per_second=1) as live:
            while True:
                time.sleep(1)
                live.update(dashboard())
    except KeyboardInterrupt:
        print("\nSentra has stopped running.")