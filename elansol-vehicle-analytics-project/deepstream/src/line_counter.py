"""Pure-Python crossing state used by the DeepStream metadata probe."""
from dataclasses import dataclass

@dataclass
class TrackState:
    previous_y: float
    counted_directions: set[str]

class LineCounter:
    def __init__(self, line_y: float, deadband: float = 12):
        self.line_y, self.deadband, self.tracks = line_y, deadband, {}

    def update(self, track_id: int, center_y: float) -> str | None:
        state = self.tracks.get(track_id)
        if state is None:
            self.tracks[track_id] = TrackState(center_y, set())
            return None
        previous = state.previous_y
        state.previous_y = center_y
        direction = None
        if previous < self.line_y - self.deadband and center_y >= self.line_y + self.deadband: direction = "IN"
        if previous > self.line_y + self.deadband and center_y <= self.line_y - self.deadband: direction = "OUT"
        if direction and direction not in state.counted_directions:
            state.counted_directions.add(direction)
            return direction
        return None
