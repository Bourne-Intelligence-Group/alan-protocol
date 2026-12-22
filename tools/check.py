#!/usr/bin/env python3
"""Check the ALAN protocol repository. Standard library only.

  python3 tools/check.py              check the specification and every vector
  python3 tools/check.py --spec-hash  print the current specification revision

Checks:
  * every clause the specification cites (e.g. [EFF-4]) is defined exactly once;
  * every vector, with its generators expanded, satisfies schema/vector.schema.json, or
    schema/encoding-vector.schema.json under encoding/ (a JSON Schema subset is
    implemented below: enough for the schemas in this repository);
  * a vector's ID matches its path, and every clause it lists exists;
  * an approved vector depends on no open decision, has at least one blind
    review that agreed, and is pinned to the current specification revision.
"""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"
SCHEMA = ROOT / "schema"
VECTORS = ROOT / "vectors"

DEFINED = re.compile(r"\*\*\[([A-Z]+(?:-[A-Z]+)*-[0-9]+)\]\*\*")
CITED = re.compile(r"\[([A-Z]+(?:-[A-Z]+)*-[0-9]+)\]")
NOT_CLAUSES = re.compile(r"^(ND|CP)-")


def spec_files():
    return sorted(p for p in SPEC.iterdir() if p.is_file() and p.suffix == ".md")


def spec_hash():
    """SHA-256 over every spec file in name order: name, NUL, bytes, NUL."""
    h = hashlib.sha256()
    for p in spec_files():
        h.update(p.name.encode("utf-8") + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def spec_version():
    m = re.search(r"\*\*Version ([0-9A-Za-z.\-]+)\.\*\*", (SPEC / "README.md").read_text("utf-8"))
    return m.group(1) if m else None


def clauses(errors):
    defined = {}
    cited = []
    for p in spec_files():
        text = p.read_text("utf-8")
        for m in DEFINED.finditer(text):
            if m.group(1) in defined:
                errors.append(f"{p.name}: clause {m.group(1)} defined again (first in {defined[m.group(1)]})")
            defined[m.group(1)] = p.name
        for m in CITED.finditer(text):
            if not NOT_CLAUSES.match(m.group(1)):
                cited.append((p.name, m.group(1)))
    for name, c in cited:
        if c not in defined:
            errors.append(f"{name}: cites [{c}], which no chapter defines")
    return defined


# --- a JSON Schema subset ---------------------------------------------------

class Schemas:
    def __init__(self):
        self.docs = {p.name: json.loads(p.read_text("utf-8")) for p in SCHEMA.glob("*.json")}

    def resolve(self, ref, base):
        doc, _, frag = ref.partition("#")
        doc = doc or base
        node = self.docs[doc]
        for part in [x for x in frag.split("/") if x]:
            node = node[part]
        return node, doc


TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def validate(schemas, s, v, base, path):
    """Returns a list of error strings."""
    if s is True or s == {}:
        return []
    errs = []
    if "$ref" in s:
        target, doc = schemas.resolve(s["$ref"], base)
        errs += validate(schemas, target, v, doc, path)
    if "type" in s:
        ts = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(TYPES[t](v) for t in ts):
            return errs + [f"{path}: expected {'/'.join(ts)}"]
    if "const" in s and v != s["const"]:
        errs.append(f"{path}: expected {s['const']!r}")
    if "enum" in s and v not in s["enum"]:
        errs.append(f"{path}: {v!r} not one of {s['enum']}")
    if isinstance(v, str):
        if "minLength" in s and len(v) < s["minLength"]:
            errs.append(f"{path}: shorter than {s['minLength']}")
        if "pattern" in s and not re.search(s["pattern"], v):
            errs.append(f"{path}: {v!r} does not match {s['pattern']}")
    if TYPES["integer"](v) and "minimum" in s and v < s["minimum"]:
        errs.append(f"{path}: below {s['minimum']}")
    if isinstance(v, list):
        if "minItems" in s and len(v) < s["minItems"]:
            errs.append(f"{path}: fewer than {s['minItems']} items")
        if s.get("uniqueItems") and len({json.dumps(x, sort_keys=True) for x in v}) != len(v):
            errs.append(f"{path}: items not unique")
        if "items" in s:
            for i, x in enumerate(v):
                errs += validate(schemas, s["items"], x, base, f"{path}[{i}]")
    if isinstance(v, dict):
        for k in s.get("required", []):
            if k not in v:
                errs.append(f"{path}: missing {k}")
        if "minProperties" in s and len(v) < s["minProperties"]:
            errs.append(f"{path}: fewer than {s['minProperties']} members")
        props = s.get("properties", {})
        for k, x in v.items():
            if k in props:
                errs += validate(schemas, props[k], x, base, f"{path}.{k}")
            elif "additionalProperties" in s:
                ap = s["additionalProperties"]
                if ap is False:
                    errs.append(f"{path}: unexpected member {k}")
                elif isinstance(ap, dict):
                    errs += validate(schemas, ap, x, base, f"{path}.{k}")
    if "oneOf" in s:
        ok = [b for b in s["oneOf"] if not validate(schemas, b, v, base, path)]
        if len(ok) != 1:
            errs.append(f"{path}: matches {len(ok)} of oneOf, need exactly 1")
    if "anyOf" in s and not any(not validate(schemas, b, v, base, path) for b in s["anyOf"]):
        errs.append(f"{path}: matches none of anyOf")
    if "not" in s and not validate(schemas, s["not"], v, base, path):
        errs.append(f"{path}: matches a forbidden form")
    if "if" in s:
        branch = "then" if not validate(schemas, s["if"], v, base, path) else "else"
        if branch in s:
            errs += validate(schemas, s[branch], v, base, path)
    return errs


def expand(x):
    """Expand the vector-file generators {"$text": [[s, n], ...]} and
    {"$list": [[item, n], ...]} (schema/README.md#generated-text-and-lists)."""
    if isinstance(x, dict):
        if set(x) == {"$text"}:
            return "".join(s * n for s, n in x["$text"])
        if set(x) == {"$list"}:
            return [expand(item) for item, n in x["$list"] for _ in range(n)]
        return {k: expand(v) for k, v in x.items()}
    if isinstance(x, list):
        return [expand(v) for v in x]
    return x


def check_vectors(defined, errors):
    schemas = Schemas()
    current = spec_hash()
    count = {"draft": 0, "reviewed": 0, "approved": 0, "disputed": 0, "withdrawn": 0}
    seen = set()
    for p in sorted(VECTORS.rglob("*.json")):
        rel = p.relative_to(VECTORS).with_suffix("").as_posix()
        try:
            v = expand(json.loads(p.read_text("utf-8")))
        except ValueError as e:
            errors.append(f"{rel}: not JSON: {e}")
            continue
        kind = "encoding-vector.schema.json" if p.parent.name == "encoding" else "vector.schema.json"
        for e in validate(schemas, schemas.docs[kind], v, kind, rel):
            errors.append(e)
        if not isinstance(v, dict):
            continue
        if v.get("vector") != rel:
            errors.append(f"{rel}: vector ID {v.get('vector')!r} does not match its path")
        if rel in seen:
            errors.append(f"{rel}: duplicate")
        seen.add(rel)
        for c in v.get("clauses", []):
            if c not in defined:
                errors.append(f"{rel}: lists clause {c}, which the specification does not define")
        prov = v.get("provenance", {})
        status = prov.get("status")
        count[status] = count.get(status, 0) + 1
        if status == "approved":
            if v.get("depends_on"):
                errors.append(f"{rel}: approved but depends on {v['depends_on']}")
            if not any(r.get("blind") and r.get("agreed") for r in prov.get("reviews", [])):
                errors.append(f"{rel}: approved without an agreeing blind review")
            if prov.get("spec", {}).get("sha256") != current:
                errors.append(f"{rel}: approved against spec {prov.get('spec', {}).get('sha256', '?')[:12]}, current is {current[:12]}")
        for r in prov.get("reviews", []):
            if not (ROOT / r.get("record", "")).is_file():
                errors.append(f"{rel}: review record {r.get('record')} does not exist")
    return count


def main():
    if "--spec-hash" in sys.argv[1:]:
        print(f"{spec_version()} {spec_hash()}")
        return 0
    errors = []
    defined = clauses(errors)
    count = check_vectors(defined, errors)
    for e in errors:
        print(e)
    print(f"spec {spec_version()} {spec_hash()[:12]}: {len(defined)} clauses; vectors: "
          + ", ".join(f"{n} {k}" for k, n in count.items() if n))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
