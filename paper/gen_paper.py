#!/usr/bin/env python3
"""Fill the results table of the paper from Tamarin logs and build the .tex."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
cfgs = ["binding", "nonbinding", "nonbinding_kdfpk"]
ROWS = [
 ("exec\\_opk\\_ot", "exec_opk_ot", "Honest run: OPK + one-time PQ prekey"),
 ("exec\\_noopk\\_lr", "exec_noopk_lr", "Honest run: no OPK + last-resort PQ prekey"),
 ("prekeys\\_authentic", "prekeys_authentic", "Alice uses only $B$'s genuine signed prekeys, unless $ik_B$ leaks or QBreak $\\le i$"),
 ("secrecy\\_A\\_classical", "secrecy_A_classical", "Alice: $SK$ secret unless $ik_B$ leaks or QBreak (KCI: $ik_A$ may leak)"),
 ("fs\\_A", "fs_A", "FS: $ik_B$ leaks after $i$ $\\Rightarrow$ $SPK$ and PQ prekey must also leak"),
 ("fs\\_A\\_honest\\_opk", "fs_A_honest_opk", "\\ldots and a genuine OPK must also leak"),
 ("opk\\_substitution\\_fs\\_loss", "opk_substitution_fs_loss", "Server swaps unsigned OPK; $SK$ leaks with no OPK revealed"),
 ("hndl\\_secrecy\\_A", "hndl_secrecy_A", "HNDL (Alice): QBreak after $i$ $\\Rightarrow$ only her PQ prekey matters"),
 ("active\\_quantum\\_attack", "active_quantum_attack", "QBreak $\\le i$ breaks $SK$ (non-goal)"),
 ("secrecy\\_B", "secrecy_B", "Bob: $SK$ secret unless $ik_A$, $spk_B$ leak or QBreak"),
 ("auth\\_B", "auth_B", "Bob agrees with Alice on $(A,B,SK)$"),
 ("auth\\_B\\_pqkey", "auth_B_pqkey", "\\ldots and on \\emph{which} PQ prekey was used"),
 ("hndl\\_secrecy\\_B", "hndl_secrecy_B", "HNDL (Bob): QBreak after $i$ $\\Rightarrow$ only Bob's own PQ prekey matters"),
 ("reencapsulation\\_attack", "reencapsulation_attack", "Same $SK$, different PQ prekeys; only Alice's prekey compromised"),
 ("hndl\\_reencapsulation\\_attack", "hndl_reencapsulation_attack", "\\ldots plus later QBreak: $SK$ leaks, Bob's prekey never compromised"),
 ("no\\_replay\\_with\\_opk", "no_replay_with_opk", "Injective agreement when an OPK is used"),
 ("no\\_replay\\_with\\_pqopk", "no_replay_with_pqopk", "Injective agreement when a one-time PQ prekey is used"),
 ("replay\\_without\\_onetime\\_keys", "replay_without_onetime_keys", "No one-time keys: Bob accepts a replay twice"),
]
res, times = {}, {}
for c in cfgs:
    log = (root / "results" / f"{c}.log").read_text()
    for m in re.finditer(r"^  (\w+) \((all-traces|exists-trace)\): (.+?) \(", log, re.M):
        res[(c, m.group(1))] = (m.group(2), m.group(3))
    t = re.search(r"processing time: ([\d.]+)s", log)
    times[c] = float(t.group(1))
def sym(c, l):
    kind, out = res[(c, l)]
    if kind == "all-traces":
        return "\\ok" if out == "verified" else "\\att" if out.startswith("falsified") else "?"
    return "\\wit" if out == "verified" else "---" if out.startswith("falsified") else "?"
rows = []
for tex, l, desc in ROWS:
    rows.append(f"\\lem{{{tex}}} & {desc} & " + " & ".join(sym(c, l) for c in cfgs) + "\\\\")
# sanity: every lemma accounted for, nothing incomplete
bad = [k for k, v in res.items() if not (v[1] == "verified" or v[1].startswith("falsified"))]
if bad: sys.exit(f"incomplete: {bad}")
helpers_ok = all(res[(c, h)][1] == "verified" for c in cfgs for h in
                 ["typ_ik","typ_spk","typ_opk","typ_pq","typ_dl","ss_secrecy","ss_secrecy_honest","dh1_secrecy_B"])
if not helpers_ok: sys.exit("a helper lemma is not verified in some configuration")
rt = " & ".join(f"{times[c]/60:.1f}\\,min" for c in cfgs)
short = f"{min(times.values())/60:.1f}--{max(times.values())/60:.1f} minutes"
src = (root / "paper" / "pqxdh_tamarin.tex.in").read_text()
src = src.replace("RESULTS-ROWS", "\n".join(rows)).replace("RUNTIMES", rt).replace("RUNTIME-SHORT", short)
(root / "paper" / "pqxdh_tamarin.tex").write_text(src)
print("\n".join(rows)); print(rt)
