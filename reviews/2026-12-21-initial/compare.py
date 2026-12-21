import json, pathlib, sys
A = {}
for p in pathlib.Path("/home/user/alan-protocol/vectors/v0.1").rglob("*.json"):
    v = json.loads(p.read_text()); A[v["vector"]] = v
def norm_id(x): return x.replace("v0.1/","")
def sub(exp, got, path, out):
    """exp must be contained in got."""
    if isinstance(exp, dict):
        if not isinstance(got, dict): out.append(f"{path}: expected {json.dumps(exp)[:150]} got {json.dumps(got)[:150]}"); return
        for k, e in exp.items():
            if k not in got: out.append(f"{path}.{k}: missing in derivation (author {json.dumps(e)[:120]})"); continue
            sub(e, got[k], f"{path}.{k}", out)
    elif isinstance(exp, list):
        if not isinstance(got, list): out.append(f"{path}: expected list got {json.dumps(got)[:150]}"); return
        for i, e in enumerate(exp):
            # match by key
            key = None
            if isinstance(e, dict):
                for kk in ("call", "observation", "transport_id"):
                    if kk in e: key = kk; break
            if key:
                m = [g for g in got if isinstance(g, dict) and g.get(key) == e[key]]
                if not m: out.append(f"{path}[{key}={json.dumps(e[key])}]: not in derivation"); continue
                sub(e, m[0], f"{path}[{json.dumps(e[key])}]", out)
            else:
                if e not in got: out.append(f"{path}: {json.dumps(e)[:150]} not in derivation")
    else:
        if exp != got: out.append(f"{path}: author {json.dumps(exp)} vs derived {json.dumps(got)}")
for f in sys.argv[1:]:
    d = json.load(open(f)); print("=====", f, d.get("reviewer_model"))
    for vid, r in d["vectors"].items():
        vid = norm_id(vid); a = A["v0.1/" + vid]; out = []
        steps = r["steps"]
        if len(steps) != len(a["steps"]): out.append(f"step count {len(steps)} vs {len(a['steps'])}")
        for i, (s, g) in enumerate(zip(a["steps"], steps)):
            e = s.get("expect", {})
            oc = g.get("outcome", {})
            for k in ("result", "error", "crashed"):
                if k in e:
                    if k == "result" and s["op"] == "inspect": continue
                    sub({k: e[k]}, oc, f"step{i}({s['op']}).outcome", out)
                    if k=="result" and isinstance(e[k],dict) and "result" in e[k] and isinstance(oc.get("result"),dict) and "reason" in oc["result"] and "reason" not in e[k]:
                        if oc["result"]["reason"] not in (None,): out.append(f"step{i}: extra reason {oc['result']['reason']}")
            if "dispatches" in e:
                gd = g.get("dispatches", [])
                if len(gd) != len(e["dispatches"]): out.append(f"step{i}({s['op']}).dispatches: author {len(e['dispatches'])} vs derived {len(gd)}")
                sub(e["dispatches"], gd, f"step{i}.dispatches", out)
            if "new_observations" in e:
                gn = g.get("new_observations", [])
                if len(gn) != len(e["new_observations"]): out.append(f"step{i}({s['op']}).new_observations: author {len(e['new_observations'])} vs derived {len(gn)}")
                sub(e["new_observations"], gn, f"step{i}.new_obs", out)
            if "state" in e:
                st = dict(e["state"]); gs = g.get("state", {})
                for ex, lk in (("calls_exactly","calls"),("observations_exactly","observations")):
                    if st.pop(ex, False) and len(gs.get(lk, [])) != len(st.get(lk, [])):
                        out.append(f"step{i}.{lk}: exactly {len(st.get(lk,[]))} vs derived {len(gs.get(lk,[]))}")
                # data compare exactly
                for subj, rs in st.get("runs", {}).items():
                    if "data" in rs and gs.get("runs", {}).get(subj, {}).get("data") != rs["data"]:
                        out.append(f"step{i}.runs.{subj}.data: author {json.dumps(rs['data'])} vs derived {json.dumps(gs.get('runs',{}).get(subj,{}).get('data'))}")
                    rs = {k: v for k, v in rs.items() if k != "data"}; st.setdefault("_r", {})[subj] = rs
                runs = st.pop("_r", {}); st.pop("runs", None)
                sub({"runs": runs} if runs else {}, gs, f"step{i}({s['op']}).state", out)
                sub(st, gs, f"step{i}({s['op']}).state", out)
        print(f"-- {vid}: {'AGREE' if not out else str(len(out))+' diffs'}")
        for o in out: print("   ", o)
