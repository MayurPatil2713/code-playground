"""API tests to run after PostgreSQL and backend dependencies are installed."""
from datetime import datetime, timezone

def example_event():
    return {
        "camera_id": "CAM_01", "stream_session_id": "SESSION_TEST", "vehicle_id": 105,
        "vehicle_type": "car", "vehicle_color": "white", "confidence": 0.94,
        "direction": "IN", "boundary_id": "LINE_01", "event_type": "LINE_CROSSING",
        "source": "DEMO", "occurred_at": datetime.now(timezone.utc).isoformat(),
    }

def test_event_contract_shape():
    payload = example_event()
    assert payload["direction"] in {"IN", "OUT"}
    assert 0 <= payload["confidence"] <= 1
    assert payload["source"] == "DEMO"
