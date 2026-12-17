# Stage 2: checks outside the planned suite (stand-in for post-release use).
import os, importlib, pytest
r = importlib.import_module(os.environ.get("RULES", "rules"))
def test_tenth_wicket_closes_innings():
    i = r.Innings(20)
    for _ in range(10): i.record(0, wicket=True)
    assert i.closed
def test_wide_does_not_use_up_a_ball():
    i = r.Innings(1)
    i.record(0, "wide")
    for _ in range(5): i.record(1)
    assert not i.closed
