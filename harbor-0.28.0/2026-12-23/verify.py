"""Run from this directory with Python 3.11+. Verify summary files without model calls."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
from datetime import datetime
import json, csv, math
if not __debug__:raise SystemExit("Use Python without -O")
base=Path(__file__).resolve().parent
def read(name):
    return json.loads((base/name).read_bytes())
def table(name):
    with (base/name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
for line in (base/"SHA256SUMS").read_text().splitlines():
    digest,name=line.split("  ")
    assert Path(name).name==name and sha256((base/name).read_bytes()).hexdigest()==digest,name
info=read("summary.json")
rows=table("oracle-verified.csv")
assert info["verified_csv_sha256"]==sha256((base/"oracle-verified.csv").read_bytes()).hexdigest()
assert len(rows)==len({x["level"] for x in rows})==len({x["result_sha256"] for x in rows})==100
assert Counter(x["tier"] for x in rows)==info["by_tier"]==dict.fromkeys(["basic","easy","medium","hard","pro"],20)
assert all(float(x["reward"])==1 and x["source"]=="oracle" and int(x["steps_done"])>0 for x in rows)
spans=[(datetime.fromisoformat(r["started_at"]),datetime.fromisoformat(r["finished_at"]),r["gpu"]) for r in rows]
for gpu in info["by_gpu"]:
    intervals=sorted((a,b) for a,b,g in spans if g==gpu)
    assert len(intervals)==info["by_gpu"][gpu]
    assert all(x[1]<=y[0] for x,y in zip(intervals,intervals[1:]))
assert math.isclose(sum((b-a).total_seconds() for a,b,g in spans)/3600,info["task_hours"])
assert math.isclose((max(b for a,b,g in spans)-min(a for a,b,g in spans)).total_seconds()/3600,info["hours"])
manifest={x["level"]:x["task_digest"] for x in rows}
trials=read("standard-complete.json")
checks=read("launch-evidence.json")["setup"]
assert len(trials)==len(checks)==5
assert set(checks)=={f"gen-{i}-0000" for i in [602,631,632,608,605]}
assert len({t["level"] for t in trials})==5
for t,c in zip(trials,table("standard-trials.csv"),strict=True):
    s=checks[t["level"]]
    assert c["level"]==t["level"] and c["result_sha256"]==t["result_sha256"]
    assert not t["diagnostic"] and manifest[t["level"]]==t["task_digest"]
    assert s["healthcheck"]=="passed" and s["harbor_reward_valid"] and not s["harbor_exception_types"]
    assert s["launch_returncode"]==0 and s["final_action"]=="finish"
    assert sum(s["reported_turn_counts"])==t["turns"] and len(s["reported_turn_counts"])==int(c["cli_result_events"])
    assert t["agent"]=="claude-code" and t["model"]=="qwen3.5-4b" and t["api_usd"]==0
    m=t["metrics"]
    assert m["source"]=="physics" and float(c["escape"])==m["escape"]==t["score"]==0
    assert float(c["progress"])==m["progress"] and int(c["robot_calls"])==m["robot_calls"]
    assert int(c["image_blocks"])==t["images"]>0
assert sum(t["metrics"]["robot_calls"] for t in trials)==1327
assert sum(t["images"] for t in trials)==585
assert sum(t["metrics"]["progress"] for t in trials)/5==0.05
assert not read("interrupted-first.json")["valid"]
assert len(read("verifier-interruptions.json"))==1 and not read("verifier-interruptions.json")[0]["valid"]
for name in ["verified-418.txt","verified-418-no-method.txt"]:
    lines=(base/name).read_text().splitlines()
    assert "SUCCESS 4/4" in lines and "TEST_EXIT 0" in lines
    assert sum(line.startswith("PASS ") for line in lines)==4
roles=read("roles.json")
assert roles["checks"]["reference_denied"] and roles["checks"]["seal_denied"] and roles["verifier_uid"]==0
old=table("trials.csv")
markers={v["tag"]:v for v in table("transport-markers.csv")}
assert len(markers)==len(old)==20 and Counter(x["transport"] for x in old)=={"HTTPS":4,"WebSocket":16}
for t in old:
    m=markers[t["tag"]]
    assert t["transport"]==m["transport"] and t["responses"]==m["responses"]
    assert (t["transport"]=="WebSocket")==bool(int(m["ws_input_markers"]) and int(m["ws_image_markers"]))
print("Summary files verified. Oracle 100/100. Five valid installed-agent trials, 0 escapes, 5% mean progress. Eight kernel checks. Twenty transport labels.")
