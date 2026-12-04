from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Runtime configuration kept outside pipeline code for repeatable demos."""

    rtsp_url: str = os.getenv("RTSP_URL", "rtsp://mediamtx:8554/traffic")
    pg_dsn: str = os.getenv(
        "DATABASE_URL", "postgresql://analytics:analytics@postgres:5432/vehicle_analytics"
    )
    source_id: str = os.getenv("SOURCE_ID", "traffic-cam-01")
    line_y: float = float(os.getenv("COUNT_LINE_Y", "540"))
    line_deadband: float = float(os.getenv("LINE_DEADBAND", "12"))
    pgie_config: str = os.getenv("PGIE_CONFIG", "/opt/app/configs/pgie_trafficcamnet.txt")
    sgie_config: str = os.getenv("SGIE_CONFIG", "/opt/app/configs/sgie_vehicle_color.txt")
    tracker_config: str = os.getenv("TRACKER_CONFIG", "/opt/app/configs/tracker_config.yml")
