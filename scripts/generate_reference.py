#!/usr/bin/env python3
"""Generate the tool and RPC reference pages from plugin sources.

The script reads each plugin's ``src/tools.ts`` for ``defineTool`` blocks and
Heimdall's ``dispatchCanvas`` switch for RPC methods, then writes trilingual
Markdown under ``.github/docs/reference/``. Descriptions stay in the source
language (English); page chrome and notes are localized.

Usage:
    python3 scripts/generate_reference.py [--root /path/to/Hermod] [--check]
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

PLUGINS = [
    ("dsh-hermod-heimdall", "Heimdall", "orchestration"),
    ("dsh-hermod-thor", "Thor", "electrical"),
    ("dsh-hermod-magni", "Magni", "mechanical"),
    ("dsh-hermod-brokkr", "Brokkr", "firmware"),
    ("dsh-hermod-mimir", "Mimir", "knowledge"),
    ("dsh-hermod-kvasir", "Kvasir", "traces"),
]


def strip_comments(text: str) -> str:
    """Remove // and /* */ comments while preserving newlines and strings."""
    out = []
    i = 0
    n = len(text)
    state = None
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if state is None:
            if ch == "'":
                state = "'"
                out.append(ch)
            elif ch == '"':
                state = '"'
                out.append(ch)
            elif ch == "`":
                state = "`"
                out.append(ch)
            elif ch == "/" and nxt == "/":
                while i < n and text[i] != "\n":
                    i += 1
                continue
            elif ch == "/" and nxt == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    if text[i] == "\n":
                        out.append("\n")
                    i += 1
                i += 2
                continue
            else:
                out.append(ch)
        else:
            out.append(ch)
            if ch == "\\" and state != "`":
                i += 1
                if i < n:
                    out.append(text[i])
            elif ch == state:
                state = None
        i += 1
    return "".join(out)


def match_braces(text: str, start: int) -> int:
    """Given index of '{', return index after its matching '}'."""
    depth = 0
    state = None
    i = start
    while i < len(text):
        ch = text[i]
        if state:
            if ch == "\\":
                i += 2
                continue
            if ch == state:
                state = None
        elif ch in "'\"`":
            state = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(text)


def read_string_literals(segment: str) -> str:
    parts = re.findall(r"'((?:\\.|[^'\\])*)'|\"((?:\\.|[^\"\\])*)\"", segment)
    values = []
    for single, double in parts:
        value = single if single or not double else double
        value = value.replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")
        values.append(value)
    return " ".join(v.strip() for v in values if v.strip()).strip()


def extract_parameters(block: str) -> list[str]:
    match = re.search(r"\bparameters:\s*\{", block)
    if not match:
        return []
    start = match.end() - 1
    end = match_braces(block, start)
    body = block[start + 1 : end - 1]
    names = []
    depth = 0
    state = None
    i = 0
    key_start = None
    while i < len(body):
        ch = body[i]
        if state:
            if ch == "\\":
                i += 2
                continue
            if ch == state:
                state = None
            i += 1
            continue
        if ch in "'\"`":
            state = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif depth == 0:
            m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*:", body[i:])
            if m and (i == 0 or body[i - 1] in "\n, "):
                names.append(m.group(1))
                i += m.end() - 1
        i += 1
    return names


def parse_tools(source: str) -> list[dict[str, object]]:
    text = strip_comments(source)
    tools = []
    for match in re.finditer(r"defineTool\(\s*\{", text):
        start = match.end() - 1
        end = match_braces(text, start)
        block = text[start:end]
        name_match = re.search(r"\bname:\s*'([^']+)'", block)
        names: list[str] = []
        descriptions: list[str] = []
        if name_match:
            names = [name_match.group(1)]
            desc_match = re.search(r"\bdescription:\s*", block)
            if desc_match:
                rest = block[desc_match.end():]
                stop = re.search(r",\s*(?:parameters|output|execute)\s*:", rest)
                segment = rest[: stop.start()] if stop else rest
                descriptions = [read_string_literals(segment)]
        elif re.search(r"const\s+tool\s*=\s*`thor_run_\$\{kind\}`", text[max(0, match.start() - 400):match.start()]):
            names = ["thor_run_erc", "thor_run_drc"]
            desc_tpl = re.search(r"description:\s*`([^`]+)`", block)
            descriptions = [
                (desc_tpl.group(1).replace("${label}", label) if desc_tpl else "")
                for label in ("ERC", "DRC")
            ]
        if not names:
            continue
        for name, description in zip(names, descriptions):
            tools.append(
                {
                    "name": name,
                    "description": description,
                    "parameters": extract_parameters(block),
                }
            )
    return tools


def parse_rpc_methods(source: str) -> list[str]:
    match = re.search(r"export async function dispatchCanvas\b", source)
    if not match:
        return []
    tail = source[match.start():]
    # Limit to the switch inside dispatchCanvas.
    switch = tail.find("switch (endpoint)")
    if switch == -1:
        return []
    section = tail[switch:]
    brace = section.find("{")
    end = match_braces(section, brace)
    body = section[brace:end]
    return re.findall(r"case\s+'([^']+)'\s*:", body)


def collect(root: pathlib.Path) -> tuple[list[dict[str, object]], list[str]]:
    tools: list[dict[str, object]] = []
    for repo, label, domain in PLUGINS:
        path = root / repo / "src" / "tools.ts"
        if not path.exists():
            continue
        for tool in parse_tools(path.read_text(encoding="utf-8")):
            tool["plugin"] = label
            tool["domain"] = domain
            tool["repo"] = repo
            tools.append(tool)
    rpc_path = root / "dsh-hermod-heimdall" / "src" / "canvas-service.ts"
    rpc = parse_rpc_methods(rpc_path.read_text(encoding="utf-8")) if rpc_path.exists() else []
    return tools, rpc


def md_escape(value: str) -> str:
    return value.replace("|", "\\|")


def render_tools(tools: list[dict[str, object]], lang: str) -> str:
    titles = {
        "en": (
            "Model tools reference",
            "Every tool registered by the Hermod plugins. Tool names, descriptions and parameter names are extracted from source by `scripts/generate_reference.py`; descriptions remain in English.",
            "Plugin",
            "Tool",
            "Parameters",
            "Description",
            "No parameters.",
        ),
        "zh": (
            "模型工具参考",
            "Hermod 插件注册的全部模型工具。工具名、描述与参数名由 `scripts/generate_reference.py` 从源码提取；描述保持英文原文。",
            "插件",
            "工具",
            "参数",
            "描述",
            "无参数。",
        ),
        "fr": (
            "Référence des outils de modèle",
            "Tous les outils enregistrés par les plugins Hermod. Noms, descriptions et paramètres sont extraits des sources par `scripts/generate_reference.py` ; les descriptions restent en anglais.",
            "Plugin",
            "Outil",
            "Paramètres",
            "Description",
            "Aucun paramètre.",
        ),
    }
    title, intro, c_plugin, c_tool, c_params, c_desc, no_params = titles[lang]
    bar = (
        f"[English](tools.md) · [中文](tools.zh.md) · [Français](tools.fr.md) · "
        "[Docs portal](https://hermod-engine.github.io/.github/)"
    )
    lines = [f"# {title}", "", bar, "", intro, ""]
    by_plugin: dict[str, list[dict[str, object]]] = {}
    for tool in tools:
        by_plugin.setdefault(str(tool["plugin"]), []).append(tool)
    for plugin in [label for _, label, _ in PLUGINS]:
        plugin_tools = by_plugin.get(plugin)
        if not plugin_tools:
            continue
        lines += [f"## {plugin}", "", f"| {c_tool} | {c_params} | {c_desc} |", "| --- | --- | --- |"]
        for tool in sorted(plugin_tools, key=lambda item: str(item["name"])):
            params = tool["parameters"]
            param_text = ", ".join(f"`{p}`" for p in params) if params else no_params
            lines.append(
                f"| `{tool['name']}` | {md_escape(param_text)} | {md_escape(str(tool['description']))} |"
            )
        lines.append("")
    lines += [
        "## Related",
        "",
    ]
    if lang == "en":
        lines.append("See [RPC reference](rpc.md), [error catalog](../errors.md) and [guides](../guides/quickstart-10-minutes.md).")
    elif lang == "zh":
        lines.append("另见 [RPC 参考](rpc.zh.md)、[错误码目录](../errors.zh.md)与[指南](../guides/quickstart-10-minutes.zh.md)。")
    else:
        lines.append("Voir [référence RPC](rpc.fr.md), le [catalogue d’erreurs](../errors.fr.md) et les [guides](../guides/quickstart-10-minutes.fr.md).")
    return "\n".join(lines).rstrip() + "\n"


def render_rpc(methods: list[str], lang: str) -> str:
    titles = {
        "en": {
            "title": "Canvas RPC reference",
            "intro": "Authenticated HTTP bridge exposed by Heimdall under `/hermod/*`. Requests use the DSH JSON-RPC envelope and are admitted through `connection.admit` (launch token or cookie). `GET /hermod/events` is a Server-Sent Events stream with `revision` events and a 15-second heartbeat.",
            "transport": "Transport",
            "endpoint": "Endpoint",
            "purpose": "Purpose",
            "rows": [
                ("`POST /hermod/<method>`", "JSON-RPC request with `method` and payload."),
                ("`GET /hermod/events?canvasId=<id>&since=<revision>`", "SSE revision stream; falls back to `canvas.watch` long-poll."),
            ],
            "method": "Method",
            "note1": "Canvas methods accepted by `dispatchCanvas` (payload fields are validated per method; canvas writes use revision CAS).",
            "notes": "Notes",
            "note2": "All methods return `{ ok: true, value }` or `{ ok: false, error: { code, message } }`. Read-only methods (`list`, `get`, `workspace`, `design.spec`, `diagnostics`, `knowledge.metrics`, `bom.*` read, `selection.*` preview/review reads, `watch`, `impact`, `mesh`, `schematic`, `drawings.preview`, `manufacturing.check`) do not advance the revision.",
        },
        "zh": {
            "title": "画布 RPC 参考",
            "intro": "Heimdall 在 `/hermod/*` 下提供的认证 HTTP 桥。请求使用 DSH JSON-RPC 信封，并经 `connection.admit`（启动 token 或 cookie）鉴权。`GET /hermod/events` 是 Server-Sent Events 流，推送 `revision` 事件并每 15 秒心跳。",
            "transport": "传输",
            "endpoint": "端点",
            "purpose": "用途",
            "rows": [
                ("`POST /hermod/<method>`", "带 `method` 与 payload 的 JSON-RPC 请求。"),
                ("`GET /hermod/events?canvasId=<id>&since=<revision>`", "SSE revision 流；不可用时回退 `canvas.watch` 长轮询。"),
            ],
            "method": "方法",
            "note1": "`dispatchCanvas` 接受的画布方法（每个方法校验 payload 字段；画布写入使用 revision CAS）。",
            "notes": "说明",
            "note2": "所有方法返回 `{ ok: true, value }` 或 `{ ok: false, error: { code, message } }`。只读方法（`list`、`get`、`workspace`、`design.spec`、`diagnostics`、`knowledge.metrics`、`bom.*` 读取、`selection.*` 预览/复核读取、`watch`、`impact`、`mesh`、`schematic`、`drawings.preview`、`manufacturing.check`）不会推进 revision。",
        },
        "fr": {
            "title": "Référence RPC du canevas",
            "intro": "Pont HTTP authentifié exposé par Heimdall sous `/hermod/*`. Les requêtes utilisent l’enveloppe JSON-RPC DSH et sont admises via `connection.admit` (jeton de lancement ou cookie). `GET /hermod/events` est un flux Server-Sent Events avec événements `revision` et battement toutes les 15 s.",
            "transport": "Transport",
            "endpoint": "Endpoint",
            "purpose": "Rôle",
            "rows": [
                ("`POST /hermod/<method>`", "Requête JSON-RPC avec `method` et payload."),
                ("`GET /hermod/events?canvasId=<id>&since=<revision>`", "Flux SSE de révision ; repli sur le long-poll `canvas.watch`."),
            ],
            "method": "Méthode",
            "note1": "Méthodes canevas acceptées par `dispatchCanvas` (payload validé par méthode ; les écritures utilisent le CAS de révision).",
            "notes": "Notes",
            "note2": "Toutes les méthodes renvoient `{ ok: true, value }` ou `{ ok: false, error: { code, message } }`. Les méthodes en lecture seule (`list`, `get`, `workspace`, `design.spec`, `diagnostics`, `knowledge.metrics`, lectures `bom.*`, lectures/prévisualisations `selection.*`, `watch`, `impact`, `mesh`, `schematic`, `drawings.preview`, `manufacturing.check`) n’avancent pas la révision.",
        },
    }
    t = titles[lang]
    bar = (
        f"[English](rpc.md) · [中文](rpc.zh.md) · [Français](rpc.fr.md) · "
        "[Docs portal](https://hermod-engine.github.io/.github/)"
    )
    lines = [f"# {t['title']}", "", bar, "", t["intro"], ""]
    lines += [f"## {t['transport']}", "", f"| {t['endpoint']} | {t['purpose']} |", "| --- | --- |"]
    for endpoint, purpose in t["rows"]:
        lines.append(f"| {endpoint} | {purpose} |")
    lines += ["", f"## {t['method']}", "", t["note1"], "", "| Method |", "| --- |"]
    for method in methods:
        lines.append(f"| `{method}` |")
    lines += ["", f"## {t['notes']}", "", t["note2"], ""]
    if lang == "en":
        lines.append("See [tool reference](tools.md), [error catalog](../errors.md) and [ADR 0001](../adr/0001-shared-canvas-sqlite.md).")
    elif lang == "zh":
        lines.append("另见[工具参考](tools.zh.md)、[错误码目录](../errors.zh.md)与 [ADR 0001](../adr/0001-shared-canvas-sqlite.zh.md)。")
    else:
        lines.append("Voir la [référence des outils](tools.fr.md), le [catalogue d’erreurs](../errors.fr.md) et l’[ADR 0001](../adr/0001-shared-canvas-sqlite.fr.md).")
    return "\n".join(lines).rstrip() + "\n"


def generate(root: pathlib.Path) -> dict[pathlib.Path, str]:
    tools, methods = collect(root)
    out: dict[pathlib.Path, str] = {}
    ref = root / ".github" / "docs" / "reference"
    for lang in ("en", "zh", "fr"):
        suffix = {"en": "", "zh": ".zh", "fr": ".fr"}[lang]
        out[ref / f"tools{suffix}.md"] = render_tools(tools, lang)
        out[ref / f"rpc{suffix}.md"] = render_rpc(methods, lang)
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[2])
    parser.add_argument("--check", action="store_true", help="exit 1 when generated files differ")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    files = generate(root)
    if args.check:
        stale = []
        for path, text in files.items():
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(str(path.relative_to(root)))
        if stale:
            print("FAIL: reference docs are stale: " + ", ".join(stale))
            return 1
        print(f"OK: {len(files)} reference docs up to date")
        return 0
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} reference docs")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
