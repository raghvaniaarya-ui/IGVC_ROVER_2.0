import sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from perception_core.lidar.acquisition import RplidarAcquisition
from perception_core.lidar.config import LidarConfig
from rplidar import SCAN_BYTE
acq=RplidarAcquisition(LidarConfig(port="COM5"))
try:
 acq.connect(); l=acq._lidar; print("INFO",l.get_info(),flush=True); print("HEALTH",l.get_health(),flush=True)
 l.start_motor(); time.sleep(.5); print("POST",l.get_health(),flush=True); l._send_cmd(SCAN_BYTE); d=l._serial_port.read(7); print("DESC",d.hex(),len(d),flush=True); b=l._serial_port.read(d[2] if len(d)==7 else 0); print("BODY",b.hex(),len(b),flush=True)
except Exception as e: print(type(e).__name__,str(e)); traceback.print_exc()
finally: acq.stop(); print("CLOSED",flush=True)
