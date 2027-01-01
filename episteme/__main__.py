"""Command line interface: python -m episteme <command>"""
import argparse
from collections import Counter

from .experiment import run
from .graph import KnowledgeGraph
from .store import load


def show(r):
    extra = f" assuming {', '.join(r.assumptions)}" if r.assumptions else ""
    return f"{r.source} {r.type.value} {r.target} [{r.context}{extra}] ({r.status.value})"


def main():
    p = argparse.ArgumentParser(prog="episteme")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("stats", "check", "experiment", "cross"):
        sub.add_parser(name)
    sub.add_parser("show").add_argument("concept")
    d = sub.add_parser("derive")
    d.add_argument("concept")
    d.add_argument("context")
    d.add_argument("--verified-only", action="store_true")
    path = sub.add_parser("path")
    path.add_argument("a")
    path.add_argument("b")
    args = p.parse_args()
    kg = KnowledgeGraph(*load())

    for cid in (getattr(args, k, None) for k in ("concept", "a", "b")):
        if cid and cid not in kg.concepts:
            p.error(f"unknown concept '{cid}'. See data/concepts.json")
    if args.cmd == "derive" and args.context not in kg.contexts:
        p.error(f"context must be one of: {', '.join(kg.contexts)}")

    if args.cmd == "stats":
        print(f"{len(kg.concepts)} concepts, {len(kg.relationships)} relationships")
        for label, key in (("type", lambda r: r.type.value), ("status", lambda r: r.status.value)):
            print(label, dict(Counter(map(key, kg.relationships))))
    elif args.cmd == "show":
        c = kg.concepts[args.concept]
        print(f"{c.name} ({c.domain})\n{c.definition}\nSource: {c.source}\n")
        for r in kg.neighbors(c.id):
            print(f"  {show(r)}\n      {r.explanation}")
    elif args.cmd == "derive":
        for target, proofs in kg.derive(args.concept, args.context, args.verified_only).items():
            for assumed, steps in proofs:
                chain = " => ".join([args.concept] + [t for _, t, _ in steps])
                note = f"  (assuming {', '.join(sorted(assumed))})" if assumed else ""
                print(f"{target}: {chain}{note}")
    elif args.cmd == "path":
        found = kg.path(args.a, args.b)
        print(" -- ".join(found) + "\n(a chain of links, not a proof)" if found else "no path")
    elif args.cmd == "cross":
        for r in kg.cross_domain():
            print(show(r))
    elif args.cmd == "check":
        bad = kg.contradictions()
        for r, proof in bad:
            print("CONTRADICTION:", show(r), "but derived via", [t for _, t, _ in proof])
        print(f"{len(bad)} contradictions")
        raise SystemExit(1 if bad else 0)
    elif args.cmd == "experiment":
        res = run(kg)
        n = res["negatives"]
        print(f"False statements in test set: {n}")
        print(f"Naive transitivity derives:   {len(res['naive_false'])}/{n}")
        for r in res["naive_false"]:
            print(f"    {r.source} => {r.target}   (false in {r.context})")
        print(f"Context-aware derives:        {len(res['aware_false'])}/{n}")


if __name__ == "__main__":
    main()
