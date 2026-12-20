"""Check the ORP JSON Schemas and the examples against them.

    python scripts/validate.py                      # schemas, examples/ and tests/invalid/
    python scripts/validate.py listing my-item.json # one file against one schema

examples/<schema>/*.json must validate against schemas/0.1/<schema>.schema.json.
tests/invalid/<schema>/*.json must fail it; each file's "_expect" names the rule it breaks.
"""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas" / "0.1"


def load_registry():
    resources = []
    for path in sorted(SCHEMAS.glob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        resources.append((schema["$id"], Resource.from_contents(schema)))
    return Registry().with_resources(resources)


def validator_for(registry, name):
    path = SCHEMAS / f"{name}.schema.json"
    if not path.exists():
        sys.exit(f"no schema named {name!r} in {SCHEMAS.relative_to(ROOT)}")
    schema = json.loads(path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())


def errors(validator, instance):
    return sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path))


def show(path, errs):
    for e in errs[:5]:
        where = "/".join(str(p) for p in e.absolute_path) or "(root)"
        print(f"    {where}: {e.message[:200]}")


def main(argv):
    registry = load_registry()

    if len(argv) == 2:
        name, file = argv
        errs = errors(validator_for(registry, name), json.loads(Path(file).read_text(encoding="utf-8")))
        if errs:
            print(f"FAIL {file}")
            show(file, errs)
            return 1
        print(f"ok   {file}")
        return 0

    failed = 0
    checked = 0
    for kind, must_pass in (("examples", True), ("tests/invalid", False)):
        for folder in sorted(p for p in (ROOT / kind).glob("*") if p.is_dir()):
            v = validator_for(registry, folder.name)
            for file in sorted(folder.glob("*.json")):
                checked += 1
                instance = json.loads(file.read_text(encoding="utf-8"))
                instance.pop("_expect", None) if not must_pass else None
                errs = errors(v, instance)
                rel = file.relative_to(ROOT).as_posix()
                if must_pass and errs:
                    failed += 1
                    print(f"FAIL {rel}")
                    show(rel, errs)
                elif not must_pass and not errs:
                    failed += 1
                    print(f"FAIL {rel}: expected to be rejected")
                else:
                    print(f"ok   {rel}")
    print(f"\n{checked} files, {failed} failed, {len(list(SCHEMAS.glob('*.schema.json')))} schemas")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
