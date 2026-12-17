"""MatchDay scoring and points-table rules (no UI, no database)."""
POINTS = {"W": 2, "T": 1, "NR": 1, "L": 0}
BALLS_PER_OVER = 6
MAX_WICKETS = 10


def valid_overs(n):
    return type(n) is int and 1 <= n <= 50


def valid_runs_off_bat(n):
    return type(n) is int and 0 <= n <= 6


class Innings:
    def __init__(self, overs):
        if not valid_overs(overs):
            raise ValueError("overs must be 1..50")
        self.overs, self.balls = overs, []

    def record(self, runs=0, extra=None, wicket=False):
        if self.closed:
            raise ValueError("innings is closed")
        if not valid_runs_off_bat(runs):
            raise ValueError("runs must be 0..6")
        if extra not in (None, "wide", "noball"):
            raise ValueError("unknown extra")
        self.balls.append((runs, extra, wicket))

    def undo(self):
        return self.balls.pop()

    @property
    def total(self):
        return sum(r + (1 if x else 0) for r, x, _ in self.balls)

    @property
    def legal_balls(self):
        return sum(1 for _, x, _ in self.balls if x is None)

    @property
    def wickets(self):
        return sum(1 for *_, w in self.balls if w)

    @property
    def closed(self):
        return (self.wickets >= MAX_WICKETS
                or self.legal_balls >= self.overs * BALLS_PER_OVER)


def nrr_balls(legal_balls, wickets, quota_overs):
    """A side bowled out is charged its full quota."""
    return quota_overs * BALLS_PER_OVER if wickets >= MAX_WICKETS else legal_balls


def standings(teams, matches):
    """match: dict a, b, result ('a','b','T','NR'), a_runs, a_balls, b_runs, b_balls."""
    t = {n: dict(team=n, pts=0, wins=0, rf=0, bf=0, ra=0, bc=0) for n in teams}
    for m in matches:
        for me, opp in (("a", "b"), ("b", "a")):
            row = t[m[me]]
            res = m["result"]
            code = res if res in ("T", "NR") else ("W" if res == me else "L")
            row["pts"] += POINTS[code]
            row["wins"] += code == "W"
            if code != "NR":
                row["rf"] += m[me + "_runs"]
                row["bf"] += m[me + "_balls"]
                row["ra"] += m[opp + "_runs"]
                row["bc"] += m[opp + "_balls"]
    for row in t.values():
        scored = row["rf"] * 6 / row["bf"] if row["bf"] else 0
        conceded = row["ra"] * 6 / row["bc"] if row["bc"] else 0
        row["nrr"] = round(scored - conceded, 3)
    return t


def rank(teams, matches, lots):
    """Order: points, wins, NRR, head-to-head (exactly two level), lots."""
    t = standings(teams, matches)
    key = lambda n: (t[n]["pts"], t[n]["wins"], t[n]["nrr"])
    order = sorted(teams, key=lambda n: (*[-v for v in key(n)], lots.index(n)))
    i = 0
    while i < len(order):
        j = i
        while j < len(order) and key(order[j]) == key(order[i]):
            j += 1
        if j - i == 2:
            x, y = order[i], order[i + 1]
            score = {x: 0, y: 0}
            for m in matches:
                if {m["a"], m["b"]} == {x, y} and m["result"] in ("a", "b"):
                    score[m[m["result"]]] += 1
            if score[y] > score[x]:
                order[i], order[i + 1] = y, x
        i = j
    return order
