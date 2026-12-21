#!/usr/bin/env python3
"""Check portable workflow docs against the MCP tool interface, without importing MCP."""
from __future__ import annotations
import ast
import json
from pathlib import Path
import re
import sys
import tomllib
from urllib.parse import urlsplit, parse_qsl

ROOT = Path(__file__).resolve().parents[1]


def tool_signatures(root):
    tree = ast.parse((root / 'metashape_mcp_server.py').read_text(encoding='utf-8'))
    result = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                   and isinstance(d.func.value, ast.Name) and d.func.value.id == 'mcp'
                   and d.func.attr == 'tool' for d in node.decorator_list):
            continue
        args = node.args
        names = [a.arg for a in args.posonlyargs + args.args]
        required = names[:len(names) - len(args.defaults)]
        required += [a.arg for a, default in zip(args.kwonlyargs, args.kw_defaults)
                     if default is None]
        result[node.name] = (set(names + [a.arg for a in args.kwonlyargs]), set(required))
    return result


def validate(root=ROOT):
    errors = []
    skill = root / 'skills/metashape-processing'
    tools = tool_signatures(root)
    catalog = json.loads((skill / 'catalog.json').read_text(encoding='utf-8'))
    version = tomllib.loads((root / 'pyproject.toml').read_text())['project']['version']
    if catalog['mcp_version'] != version:
        errors.append('MCP version changed: review protocol compatibility and catalog')
    ids = set()
    source_text = (skill / 'references/sources.md').read_text(encoding='utf-8')
    index = (skill / 'SKILL.md').read_text(encoding='utf-8')
    for row in catalog['protocols']:
        if row['id'] in ids:
            errors.append(f"Duplicate protocol: {row['id']}")
        ids.add(row['id'])
        path = skill / row['file']
        if not path.is_file():
            errors.append(f'Missing protocol: {path}')
            continue
        content = path.read_text(encoding='utf-8')
        if row['file'] not in index:
            errors.append(f"Protocol not routed from SKILL.md: {row['id']}")
        if not row.get('status') or 'Статус:' not in content:
            errors.append(f"Missing validation status: {row['id']}")
        for name in row['tools']:
            if name not in tools:
                errors.append(f"{row['id']}: unknown MCP tool {name}")
            if f'`{name}`' not in content:
                errors.append(f"{row['id']}: catalog tool not documented: {name}")
        for source in row['sources']:
            if f'| {source} |' not in source_text:
                errors.append(f"{row['id']}: unknown source {source}")
    for path in skill.rglob('*.md'):
        content = path.read_text(encoding='utf-8')
        for href in re.findall(r'\]\(([^)]+)\)', content):
            parsed = urlsplit(href)
            if parsed.scheme in ('http', 'https'):
                if any(k.lower().startswith('utm_') for k, _ in parse_qsl(parsed.query)):
                    errors.append(f'{path.name}: tracking parameter in {href}')
            elif not parsed.scheme and parsed.path:
                target = (path.parent / parsed.path).resolve()
                if not target.is_relative_to(skill.resolve()) or not target.exists():
                    errors.append(f'{path.name}: broken/nonportable link {href}')
        if re.search(r'\bTODO\b|\[insert\b', content, re.I):
            errors.append(f'{path.name}: unfinished template')
    for example in json.loads((skill / 'references/examples.json').read_text()):
        name, arguments = example['tool'], example['arguments']
        if name not in tools:
            errors.append(f'Example: unknown tool {name}')
            continue
        accepted, required = tools[name]
        if extra := set(arguments) - accepted:
            errors.append(f'{name}: unsupported arguments {sorted(extra)}')
        if missing := required - set(arguments):
            errors.append(f'{name}: missing required arguments {sorted(missing)}')
    return errors, len(catalog['protocols']), len(tools)


if __name__ == '__main__':
    errors, protocols, tools = validate()
    for error in errors:
        print('ERROR:', error)
    if errors:
        sys.exit(1)
    print(f'Validated {protocols} protocols against {tools} MCP tools; links and example argument names OK.')
    print('Static validation only: no live Metashape acceptance or runtime Task schema validation.')
