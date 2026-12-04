import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "deepstream" / "src"))
from line_counter import LineCounter

def test_counts_each_direction_once_per_track():
    counter = LineCounter(line_y=100, deadband=5)
    assert counter.update(10, 80) is None
    assert counter.update(10, 106) == "IN"
    assert counter.update(10, 130) is None
    assert counter.update(10, 94) == "OUT"
    assert counter.update(10, 80) is None
