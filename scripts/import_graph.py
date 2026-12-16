#!/usr/bin/env python3
"""Recover the module dependency graph from source code (AST) and print Mermaid.

Usage: python scripts/import_graph.py <file-or-dir> [...]
Wildcard imports are drawn as dashed edges labelled 'import *'.
"""
import ast
import sys
from pathlib import Path


def imports(path):
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            found.update((a.name, False) for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            star = any(a.name == "*" for a in node.names)
            prefix = "." * node.level
            if node.module:
                found.add((prefix + node.module, star))
            else:
                found.update((prefix + a.name, False) for a in node.names)
    return found


def node_id(text):
    return "n_" + "".join(ch if ch.isalnum() else "_" for ch in text)


def main(args):
    files = []
    for arg in args:
        p = Path(arg)
        files.extend(sorted(p.glob("*.py")) if p.is_dir() else [p])
    print("flowchart LR")
    for f in files:
        src = node_id(str(f))
        print(f'    {src}["{f}"]')
        for target, star in sorted(imports(f)):
            arrow = "-.->|import *|" if star else "-->"
            print(f'    {src} {arrow} {node_id(target)}["{target}"]')


if __name__ == "__main__":
    main(sys.argv[1:])
