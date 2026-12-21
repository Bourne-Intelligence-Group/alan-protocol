import json,glob,sys
sys.path.insert(0,'/tmp/ap-remote/tools'); from check import expand
def norm(x):
    x=expand(x)
    if isinstance(x,dict):
        if set(x)=={"namespace_of"}: return x["namespace_of"]
        d={("observation" if k=="ref" else k):norm(v) for k,v in x.items() if not k.startswith('$note')}
        if isinstance(d.get("runs"),list): d["runs"]={r["subject"]:r for r in d["runs"]}
        return d
    if isinstance(x,list): return [norm(v) for v in x]
    return x
def sub(exp,got,path):
    out=[]
    if isinstance(exp,dict):
        if not isinstance(got,dict): return [f"{path}: expected object, got {str(got)[:80]}"]
        for k,v in exp.items():
            if k in ('calls_exactly','observations_exactly'): continue
            if k not in got:
                if v in (None,False,0): continue
                out.append(f"{path}.{k}: missing"); continue
            out+=sub(v,got[k],path+'.'+k)
    elif isinstance(exp,list):
        if not isinstance(got,list): return [f"{path}: expected list"]
        for i,e in enumerate(exp):
            # match by call/observation/transport_id
            key=next((k for k in ('call','observation','transport_id') if isinstance(e,dict) and k in e),None)
            if key:
                m=[g for g in got if isinstance(g,dict) and g.get(key)==e[key]]
                if not m: out.append(f"{path}[{key}={str(e[key])[:60]}]: missing"); continue
                out+=sub(e,m[0],f"{path}[{i}]")
            else:
                if e not in got: out.append(f"{path}[{i}]: {str(e)[:80]} not in got")
    else:
        if exp!=got: out.append(f"{path}: expected {str(exp)[:80]} got {str(got)[:80]}")
    return out
for f in sorted(glob.glob('out/*.json')):
    r=json.load(open(f)); print('==',f)
    for vid,d in r['vectors'].items():
        v=norm(json.load(open(f'/tmp/ap-remote/vectors/{vid}.json')))
        steps=norm(d['steps'])
        for i,s in enumerate(v['steps']):
            e=s['expect']; g=steps[i] if i<len(steps) else {}
            o=g.get('outcome',{})
            for k in ('result','error','crashed'):
                if k in e: 
                    for m in sub(e[k],o.get(k),f'{vid}#{i}.{k}'): print(m)
            if 'dispatches' in e:
                gd=g.get('dispatches',[])
                if len(gd)!=len(e['dispatches']) or sub(e['dispatches'],gd,''): print(f'{vid}#{i}.dispatches differ', str(gd)[:200])
            if 'state' in e:
                gs=g.get('state',{})
                # allow per-store nesting
                if isinstance(gs,dict) and s.get('store') in gs and 'runs' not in gs: gs=gs[s['store']]
                for m in sub(e['state'],gs,f'{vid}#{i}.state'): print(m)
