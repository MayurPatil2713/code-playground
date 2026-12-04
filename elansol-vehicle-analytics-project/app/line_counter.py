"""Track-aware line crossing state machine."""
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class TrackState:
    previous_y: float
    counted: bool = False


class LineCounter:
    """Emits exactly one IN/OUT event per tracker ID at the configured horizontal line."""

    def __init__(self, line_y: float, deadband: float = 12) -> None:
        self.line_y = line_y
        self.deadband = deadband
        self.tracks: Dict[int, TrackState] = {}

    def update(self, object_id: int, center_y: float) -> Optional[str]:
        state = self.tracks.get(object_id)
        if state is None:
            self.tracks[object_id] = TrackState(center_y)
            return None
        previous = state.previous_y
        state.previous_y = center_y
        if state.counted:
            return None
        moving_down = previous < self.line_y - self.deadband and center_y >= self.line_y + self.deadband
        moving_up = previous > self.line_y + self.deadband and center_y <= self.line_y - self.deadband
        if moving_down or moving_up:
            state.counted = True
            return "IN" if moving_down else "OUT"
        return None
