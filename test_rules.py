import os, importlib, pytest
r = importlib.import_module(os.environ.get("RULES", "rules"))

@pytest.mark.parametrize("n,ok", [(0,False),(1,True),(2,True),(49,True),(50,True),(51,False)])
def test_bva_overs(n, ok): assert r.valid_overs(n) is ok

@pytest.mark.parametrize("n,ok", [(-1,False),(0,True),(1,True),(5,True),(6,True),(7,False)])
def test_bva_runs(n, ok): assert r.valid_runs_off_bat(n) is ok

@pytest.mark.parametrize("v", [2.5, "4", None])
def test_ep_non_integer(v): assert not r.valid_overs(v) and not r.valid_runs_off_bat(v)

@pytest.mark.parametrize("extra,legal,total", [(None,1,2),("wide",0,3),("noball",0,3)])
def test_ep_delivery_type(extra, legal, total):
    i = r.Innings(20); i.record(2, extra)
    assert (i.legal_balls, i.total) == (legal, total)

def test_innings_closes_at_quota():
    i = r.Innings(1)
    for _ in range(6): i.record(1)
    with pytest.raises(ValueError): i.record(1)

def test_undo():
    i = r.Innings(5); i.record(4); i.record(6); i.undo()
    assert (i.total, i.legal_balls) == (4, 1)

@pytest.mark.parametrize("res,pa,pb", [("a",2,0),("b",0,2),("T",1,1),("NR",1,1)])
def test_dt_points(res, pa, pb):
    t = r.standings("AB", [M("A","B",res)])
    assert (t["A"]["pts"], t["B"]["pts"]) == (pa, pb)

def M(a, b, res, ar=100, ab=120, br=100, bb=120):
    return dict(a=a, b=b, result=res, a_runs=ar, a_balls=ab, b_runs=br, b_balls=bb)

def test_nrr_partial_over():
    # 100 off 10.3 overs (63 balls) v 90 off 20 overs
    t = r.standings("AB", [M("A","B","a",100,63,90,120)])
    assert t["A"]["nrr"] == round(100*6/63 - 4.5, 3)

def test_nrr_all_out():
    assert r.nrr_balls(90, 10, 20) == 120
    assert r.nrr_balls(90, 9, 20) == 90

def test_nrr_ignores_no_result():
    base = [M("A","B","a",150,120,100,120)]
    assert r.standings("AB", base)["A"]["nrr"] == r.standings("AB", base+[M("A","B","NR",10,6,0,0)])["A"]["nrr"]

# Tie-break decision table
def test_tb_points_first():
    assert r.rank("AB", [M("A","B","b")], "AB") == ["B","A"]

def test_tb_wins_before_nrr():
    ms = [M("A","C","a",101,120,100,120), M("B","C","T"), M("B","D","T"), M("A","D","b",10,120,200,120)]
    o = r.rank("ABCD", ms, "BACD"); assert o.index("A") < o.index("B")

def test_tb_nrr_before_head_to_head():
    ms = [M("B","A","a",101,120,100,120), M("A","C","a",200,120,50,120), M("D","B","a",200,120,50,120)]
    o = r.rank("ABCD", ms, "ABCD"); assert o.index("A") < o.index("B")

def test_tb_head_to_head():
    ms = [M("A","B","b"), M("A","C","a"), M("D","B","a"), M("D","C","a")]
    o = r.rank("ABCD", ms, "ABCD"); assert o.index("B") < o.index("A")

def test_tb_three_level_uses_lots():
    ms = [M("A","B","a"), M("B","C","a"), M("C","A","a")]
    assert r.rank("ABC", ms, "CBA") == ["C","B","A"]

def test_tb_lots_when_never_met():
    ms = [M("A","C","a"), M("B","D","a")]
    assert r.rank("ABCD", ms, "BADC")[:2] == ["B","A"]

# Regression tests added for the two defects the planned suite missed (D12, D13)
def test_tb_head_to_head_over_two_meetings():
    ms = [M("A","B","b"), M("A","B","b"), M("A","C","a"), M("A","D","a"), M("C","D","a"), M("D","C","a")]
    o = r.rank("ABCD", ms, "ABCD"); assert o.index("B") < o.index("A")

def test_wide_keeps_over_open():
    i = r.Innings(1); i.record(0, "wide")
    for _ in range(5): i.record(1)
    assert not i.closed
