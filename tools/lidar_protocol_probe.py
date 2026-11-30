"""One-shot protocol diagnostic; reads only one scan descriptor/body."""
import sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rplidar import RPLidar, SCAN_BYTE

lidar = None
try:
    lidar = RPLidar("COM5", baudrate=115200, timeout=2)
    print("INFO", lidar.get_info(), flush=True)
    print("HEALTH", lidar.get_health(), flush=True)
    lidar.start_motor(); time.sleep(0.5); print("POST_MOTOR_HEALTH", lidar.get_health(), flush=True); lidar._send_cmd(SCAN_BYTE)
    descriptor = lidar._serial_port.read(7)
    print("DESCRIPTOR", descriptor.hex(" "), "len", len(descriptor), flush=True)
    if len(descriptor) == 7:
        size = descriptor[2]; dtype = descriptor[6]
        print("DESCRIPTOR_FIELDS", size, descriptor[5], dtype, flush=True)
        body = lidar._serial_port.read(size)
        print("BODY", body.hex(" "), "len", len(body), flush=True)
except Exception as exc:
    print(type(exc).__name__, str(exc), flush=True); traceback.print_exc()
finally:
    if lidar is not None:
        try: lidar.stop()
        except Exception: pass
        try: lidar.stop_motor()
        except Exception: pass
        try: lidar.disconnect()
        except Exception: pass
    print("CLOSED", flush=True)
