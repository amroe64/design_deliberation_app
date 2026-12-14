"""Check the ARC (real AI) Mediator code without ARC: runs a full 12-student session with MEDIATOR=llm
against a fake ARC in tests/fake_arc. No key, no network, and no packages beyond Python itself.

    python tests/arc_test.py ok          # or: flaky, overbudget, empty, nomodel, vpn, all
"""
import asyncio, os, subprocess, sys, tempfile, types
HERE = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(HERE)
sc = sys.argv[1] if len(sys.argv) > 1 else "all"
if sc == "all":
    bad = [s for s in ("ok", "flaky", "overbudget", "empty", "nomodel", "vpn")
           if subprocess.call([sys.executable, "-I", os.path.abspath(__file__), s]) != 0]
    print("ALL PASSED" if not bad else f"FAILED: {bad}"); sys.exit(1 if bad else 0)
sys.path.insert(0, os.path.join(HERE, "fake_arc")); sys.path.insert(0, root)
os.environ.update(MEDIATOR="llm", ARC_API_BASE="https://fake.invalid/api/v1", ARC_API_KEY="test-not-a-key", FAKE_ARC=sc, AI_TIMEOUT="20")
import openai
from server import mediator as M
real_sleep = asyncio.sleep
fast = types.ModuleType("fastasyncio"); fast.__dict__.update(asyncio.__dict__)
async def quick(s, *a, **k): await real_sleep(0)
fast.sleep = quick; M.asyncio = fast
from server.db import DB
from server.game import Game
from server import content as C

async def main():
    g = Game(DB(tempfile.mktemp(suffix=".sqlite3")))
    assert g.mediator.real, "LLM mediator not active"
    t = await g.mediator.test()
    print("test():", {k: t.get(k) for k in ("ok", "model_listed", "finish_reason", "error")})
    g.settings["threshold"] = 0; g.settings["fallback"] = list(C.COND_KEYS)
    for _ in range(12):
        s = g.join(bot=True); s["consent"] = True
    g.form_teams()
    for _ in range(3000):
        g.simulate_step(prob=1); await real_sleep(0.005)
        if all(all(r["step"] == "done" for r in T["roles"].values() if r) for T in g.teams.values()): break
    stuck = {T["cond"]: [r["step"] for r in T["roles"].values() if r] for T in g.teams.values()
             if not all(r["step"] == "done" for r in T["roles"].values() if r)}
    assert not stuck, stuck
    log = g.stats.get("log", [])
    st = {}
    for x in log: st[x["status"]] = st.get(x["status"], 0) + 1
    calls = sum(len(T.get("ai_calls", [])) for T in g.teams.values())
    print(f"{sc}: turns={len(log)} status={st} requests={calls} retries={sum(x['retries'] for x in log)} "
          f"repairs={sum(x['repairs'] for x in log)} fallbacks={g.stats['fallbacks']} fake_calls={len(openai.CALLS)}")
    print("   max history sent:", max((c['n_msgs'] for c in openai.CALLS), default=0), "max_tokens:", {c['max_tokens'] for c in openai.CALLS}, "extra:", {str(c['extra']) for c in openai.CALLS})
    return st, log
st, log = asyncio.run(main())
exp = {"ok": {"ok"}, "flaky": {"ok"}, "overbudget": {"ok"}, "empty": {"ok"}, "nomodel": {"network"}, "vpn": {"network"}}[sc]
assert set(st) == exp, (sc, st)
if sc == "flaky": assert sum(x["retries"] for x in log) > 0
if sc in ("overbudget", "empty"): assert sum(x["repairs"] for x in log) > 0
print("PASS", sc)
