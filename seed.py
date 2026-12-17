# Fault seeding: writes rules_seeded.py with 13 typical mistakes injected into rules.py.
s = open("rules.py").read()
faults = [
 ("D01","1 <= n <= 50","1 <= n < 50"),
 ("D02","and 1 <= n <","and 0 <= n <"),
 ("D03","0 <= n <= 6","0 <= n < 6"),
 ("D04","if x is None)",'if x != "noball")'),
 ("D05",'row["bf"] += m[me + "_balls"]','row["bf"] += m[me + "_balls"] // 6 * 6'),
 ("D06","quota_overs * BALLS_PER_OVER if wickets >= MAX_WICKETS else legal_balls","legal_balls"),
 ("D07",'if code != "NR":',"if True:"),
 ("D08",'"NR": 1','"NR": 0'),
 ("D09","if j - i == 2:","if j - i >= 2:"),
 ("D10",'(t[n]["pts"], t[n]["wins"], t[n]["nrr"])','(t[n]["pts"], t[n]["nrr"], t[n]["wins"])'),
 ("D11","MAX_WICKETS = 10","MAX_WICKETS = 11"),
 ("D12",'m["result"] in ("a", "b"):\n                    score[m[m["result"]]] += 1','m["result"] in ("a", "b"):\n                    score[m[m["result"]]] = 1 - score[m[m["result"]]]'),
 ("D13","or self.legal_balls >= self.overs","or len(self.balls) >= self.overs"),
]
import sys
only = sys.argv[1:] 
for i, a, b in faults:
    if only and i not in only: continue
    assert s.count(a) >= 1, i
    s = s.replace(a, b, 1)
open("rules_seeded.py","w").write(s)
