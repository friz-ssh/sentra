
import os
import glob

def get_temp():
    print("--- Searching for temperature sensors via /sys/class/thermal/ ---")
    thermal_zones = glob.glob('/sys/class/thermal/thermal_zone*')

    if not thermal_zones:
        print("Failed: thermal_zone directory not found.")
        return

    for zone in thermal_zones:
        try:
            with open(os.path.join(zone, 'type'), 'r') as f:
                sensor_name = f.read().strip()

            with open(os.path.join(zone, 'temp'), 'r') as f:
                temp_raw = int(f.read().strip())
                temp_celsius = temp_raw / 1000.0

            zone_id = os.path.basename(zone)

            print(f"[{zone_id}] {sensor_name}: {temp_celsius}°C")
        except FileNotFoundError:
            continue
        except Exception as e:
            print(f"Error reading {zone}: {e}")

if __name__ == "__main__":
    get_temp()