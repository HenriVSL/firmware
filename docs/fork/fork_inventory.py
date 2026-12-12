#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Henri Lavikainen
"""Writes a text inventory of what a DeltaMM build offers on the radio,
read from the sources of a git ref without building anything.

    fork_inventory.py <ref> [--repo <path>] [--out <file>]

Sections: version, source files, menu tree, views, key hints, key
handling (ui.cpp and menu.cpp), dedicated mode key uses, activity pages,
console commands (help texts and the words the parsers match) and the
preferences record. Output is deterministic and has no line numbers, so
two builds' inventories diff cleanly:

    diff -u docs/fork/inventory/<old>.txt docs/fork/inventory/<new>.txt

Key handling is read by a small brace scanner, not a compiler: each rule is
an if (or a case) inside a key or knob handler, with the conditions around
it. Rules keep their source order under the same context, because an
earlier branch of an if/else chain wins. Python 3 standard library only.
"""

import argparse
import re
import subprocess
import sys


# ---------------------------------------------------------------- git access


class Tree:
    def __init__(self, repo, ref):
        self.repo = repo
        self.ref = ref
        self.commit = self._git("rev-parse", "--verify", ref + "^{commit}").strip()
        self.files = set(self._git("ls-tree", "-r", "--name-only", self.commit).split("\n")) - {""}

    def _git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True).stdout

    def has(self, path):
        return path in self.files

    def read(self, path):
        if path not in self.files:
            return ""
        return self._git("show", f"{self.commit}:{path}")

    def glob(self, prefix, suffixes):
        return sorted(f for f in self.files if f.startswith(prefix) and f.endswith(suffixes))


# ---------------------------------------------------------------- C++ scanning


def strip_comments(src):
    """The source with comments blanked (offsets kept) and their text
    returned per line end, so enum comments can still be read."""
    out = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join("\n" if ch == "\n" else " " for ch in src[i:j]))
            i = j
        elif c == '"' or (c == "'" and not (i > 0 and src[i - 1].isalnum())):
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i : j + 1])
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


class Block:
    def __init__(self, header, start, parent):
        self.header = norm(header)
        self.start = start  # index after '{'
        self.end = None  # index of '}'
        self.parent = parent
        self.children = []


def scan_blocks(code):
    """Blocks of comment-free code: each '{...}' with the text before it
    back to the previous ';', '{' or '}' outside parentheses."""
    root = Block("", 0, None)
    cur = root
    stmt_start = 0
    paren = 0
    paren_stack = []
    i = 0
    n = len(code)
    while i < n:
        c = code[i]
        if c == '"' or (c == "'" and not (i > 0 and code[i - 1].isalnum())):
            j = i + 1
            while j < n and code[j] != c:
                j += 2 if code[j] == "\\" else 1
            i = j + 1
            continue
        if c == "#" and not code[code.rfind("\n", 0, i) + 1 : i].strip():
            j = code.find("\n", i)
            i = n if j < 0 else j
            stmt_start = i
            continue
        if c == "(":
            paren += 1
        elif c == ")":
            paren = max(0, paren - 1)
        elif c == "{":
            b = Block(code[stmt_start:i], i + 1, cur)
            cur.children.append(b)
            cur = b
            paren_stack.append(paren)
            paren = 0
            stmt_start = i + 1
        elif c == "}":
            cur.end = i
            if cur.parent is not None:
                cur = cur.parent
            paren = paren_stack.pop() if paren_stack else 0
            stmt_start = i + 1
        elif c == ";" and paren == 0:
            stmt_start = i + 1
        i += 1
    root.end = n
    return root


def walk(block):
    yield block
    for ch in block.children:
        yield from walk(ch)


def body_summary(code, block, statements=2, width=110):
    """The block's first statements, nested blocks shortened to {...}."""
    parts = []
    pos = block.start
    for ch in block.children:
        parts.append(code[pos : ch.start])
        parts.append("...")
        pos = ch.end
    parts.append(code[pos : block.end])
    text = norm("".join(parts))
    out = []
    depth = 0
    cur = ""
    for c in text:
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth -= 1
        if c == ";" and depth == 0:
            out.append(cur.strip())
            cur = ""
            if len(out) == statements:
                break
        else:
            cur += c
    if cur.strip() and len(out) < statements:
        out.append(cur.strip())
    out = [s if len(s) <= width else s[: width - 3] + "..." for s in out if s]
    return "; ".join(out) if out else "(nothing)"


IF_RE = re.compile(r"^(?:else\s+)?if\s*(?:constexpr\s*)?\((.*)\)$")
LAMBDA_RE = re.compile(r"(?:^|[\s,(])auto\s+(\w+)\s*=\s*\[")
HANDLER_RE = re.compile(r"\[&?\]\s*\(\s*const\s+([\w:]+)\s*&")
FUNC_RE = re.compile(r"([A-Za-z_][\w:]*)\s*\([^;]*\)\s*(?:const\s*)?(?:noexcept\s*)?$")


def describe(header):
    """('if', cond) / ('lambda', name) / ('on', type) / ('case', text) /
    ('func', name) / (None, header)."""
    h = header
    m = IF_RE.match(h)
    if m:
        return "if", m.group(1)
    m = LAMBDA_RE.search(h)
    if m:
        return "lambda", m.group(1)
    m = HANDLER_RE.search(h)
    if m:
        return "on", m.group(1).split("::")[-1]
    if h.startswith("case ") or h.startswith("default"):
        return "case", h
    if h.startswith("namespace") or h == "else" or h.startswith("switch") or h.startswith("while") or h.startswith("for"):
        return None, h
    m = FUNC_RE.search(h)
    if m and "=" not in h and not h.startswith(("return", "if", "else")):
        return "func", m.group(1)
    return None, h


def function_of(block):
    name = None
    b = block
    while b is not None:
        kind, what = describe(b.header)
        if kind == "func":
            name = what
        b = b.parent
    return name or "?"


# Handlers whose ifs are all key or knob rules.
KEY_HANDLERS = {"KeyEvent", "EncoderClicks"}
SKIP_CONDITIONS = ("inbox.receive",)


def key_rules(code, src_name):
    root = scan_blocks(code)
    rules = []
    for b in walk(root):
        kind, cond = describe(b.header)
        if kind != "if" or any(s in cond for s in SKIP_CONDITIONS):
            continue
        # The context: handler or key lambda, then the ifs and cases on
        # the way down.
        path = []
        in_key = "Key::" in cond
        a = b.parent
        while a is not None:
            k, what = describe(a.header)
            if k == "on":
                path.append("on " + what)
                in_key = in_key or what in KEY_HANDLERS
                break
            if k == "lambda":
                path.append(what)
                in_key = in_key or any(w in what.lower() for w in ("key", "knob"))
                break
            if k == "func":
                path.append(what)
                break
            if k == "if" and not any(s in what for s in SKIP_CONDITIONS):
                path.append("if " + what)
            elif k == "case":
                path.append(what)
            a = a.parent
        if not in_key:
            continue
        path.reverse()
        rules.append((src_name + ": " + " > ".join(path), "if " + cond + "  ->  " + body_summary(code, b)))
    # switch cases on keys
    for m in re.finditer(r"((?:case\s+(?:services::)?Key::\w+\s*:\s*)+)\{?(.*?)(?=\bcase\b|\bdefault\b|\})", code, re.S):
        labels = ", ".join(re.findall(r"Key::\w+", m.group(1)))
        action = norm(m.group(2))
        action = action if len(action) <= 110 else action[:107] + "..."
        holder = root
        for b in walk(root):
            if b.start <= m.start() < (b.end or 0):
                holder = b
        rules.append((src_name + ": " + function_of(holder) + " switch", "case " + labels + "  ->  " + (action or "(falls through)")))
    # stable sort on the context keeps the source order inside one context
    rules.sort(key=lambda r: r[0])
    return [f"key {ctx} :: {rule}" for ctx, rule in rules]


def enum_values(code_with_comments, name):
    """[(value, comment)] of 'enum class <name>'."""
    m = re.search(r"enum class " + name + r"\b[^{]*\{(.*?)\};", code_with_comments, re.S)
    if not m:
        return []
    out = []
    for line in m.group(1).split("\n"):
        mm = re.match(r"\s*(\w+)\s*(?:=\s*[^,]+)?,?\s*(?://\s*(.*))?$", line)
        if mm and mm.group(1):
            out.append((mm.group(1), (mm.group(2) or "").strip()))
    return out


def literals(text):
    """Adjacent string literals joined."""
    out = []
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"(?:\s*"((?:[^"\\]|\\.)*)")*', text):
        out.append("".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(0))))
    return out


def split_top(text, sep=","):
    parts, depth, cur, in_str = [], 0, "", False
    for c in text:
        if c == '"':
            in_str = not in_str
        if not in_str:
            if c in "([{<":
                depth += 1
            elif c in ")]}>":
                depth -= 1
        if c == sep and depth == 0 and not in_str:
            parts.append(cur)
            cur = ""
        else:
            cur += c
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def with_ifdefs(src):
    """Each line with the preprocessor conditions it sits under."""
    stack = []
    tags = []
    for line in src.split("\n"):
        s = line.strip()
        if s.startswith("#ifdef"):
            stack.append(s.split()[1])
        elif s.startswith("#ifndef"):
            stack.append("!" + s.split()[1])
        elif s.startswith("#if "):
            stack.append(s[4:].strip())
        elif s.startswith("#else") and stack:
            top = stack.pop()
            stack.append(top[1:] if top.startswith("!") else "!" + top)
        elif s.startswith("#endif") and stack:
            stack.pop()
        tags.append(" && ".join(stack))
    return tags


# ---------------------------------------------------------------- sections


def section_version(t):
    cm = t.read("CMakeLists.txt")
    ver = re.search(r"project\s*\([^)]*VERSION\s+([\d.]+)", cm, re.S)
    rel = re.search(r"set\s*\(\s*DMM_FORK_RELEASE\s+(\w+)\s*\)", cm)
    version = ver.group(1) if ver else "?"
    if rel:
        version += "-6HL-" + rel.group(1)
    return ["version " + version, "commit " + t.commit]


def section_sources(t):
    out = []
    for prefix in ("app/src/", "services/src/", "services/include/dmm/services/"):
        for f in t.glob(prefix, (".cpp", ".h")):
            out.append("source " + f)
    return out


def parse_new_menu(t):
    h = t.read("app/src/menu.h")
    src = t.read("app/src/menu.cpp")
    items = [v for v, _ in enum_values(h, "Item") if v != "Count"]
    groups = [v for v, _ in enum_values(h, "Group") if v != "Count"]
    code = strip_comments(src)
    tags = with_ifdefs(src)

    def tag_at(pos):
        return tags[code.count("\n", 0, pos)]

    rows = {}
    for m in re.finditer(r"constexpr Row (\w+)\[\]\s*=\s*\{(.*?)\};", code, re.S):
        entries = re.findall(r"(Group|Item)::(\w+)", m.group(2))
        rows.setdefault(m.group(1), []).append((tag_at(m.start()), entries))
    abouts = {}
    for m in re.finditer(r"constexpr std::string_view (\w+)\s*=\s*\"([^\"]*)\";", code):
        abouts.setdefault(m.group(1), []).append((tag_at(m.start()), m.group(2)))
    ginfo = []
    m = re.search(r"GroupInfo Groups\[\]\s*=\s*\{(.*?)\n\};", code, re.S)
    for e in re.findall(r"\{([^{}]*)\}", m.group(1)) if m else []:
        f = split_top(e)
        label = literals(f[0])[0]
        about = literals(f[1])[0] if f[1].startswith('"') else f[1]
        ginfo.append((label, about, f[2]))
    iinfo = []
    m = re.search(r"ItemInfo Items\[\]\s*=\s*\{(.*?)\n\};", code, re.S)
    for e in re.findall(r"\{([^{}]*)\}", m.group(1)) if m else []:
        f = split_top(e)
        iinfo.append((literals(f[0])[0], literals(f[1])[0] if len(f) > 1 and literals(f[1]) else "", f[2].split("::")[-1] if len(f) > 2 else ""))
    return items, groups, rows, abouts, ginfo, iinfo


def release_variant(variants):
    """The rows a release image has: the variant without a debug-only
    condition."""
    for tag, v in variants:
        if not tag or tag.startswith("!"):
            return v
    return variants[0][1]


def section_menu_new(t):
    items, groups, rows, abouts, ginfo, iinfo = parse_new_menu(t)
    out = []
    gi = dict(zip(groups, ginfo))
    ii = dict(zip(items, iinfo))

    def about_text(about):
        if about in abouts:
            return release_variant(abouts[about])
        return about

    def walk_group(g, path, numbers, seen):
        label, about, var = gi[g]
        if g in seen:
            return
        seen = seen | {g}
        variants = rows.get(var, [])
        for tag, v in variants:
            if tag and not tag.startswith("!"):
                out.append(f"menu-variant [{tag}] {' > '.join(path) or 'Menu'}: " + ", ".join(n for _, n in v))
        for idx, (kind, name) in enumerate(release_variant(variants) if variants else [], 1):
            num = numbers + [str(idx)]
            if kind == "Group":
                glabel, gabout, _ = gi[name]
                out.append(f"menu {'.'.join(num):<8} {' > '.join(path + [glabel])}  [group {name}]  -- {about_text(gabout)}")
                walk_group(name, path + [glabel], num, seen)
            else:
                ilabel, iabout, ikind = ii.get(name, ("?", "", ""))
                out.append(f"menu {'.'.join(num):<8} {' > '.join(path + [ilabel])}  [{name}]  -- {iabout}")

    walk_group(groups[0], [], [], set())
    reached = {n for line in out for n in re.findall(r"\[(?:group )?(\w+)\]", line)}
    for it in items:
        if it not in reached:
            label, about, kind = ii.get(it, ("?", "", ""))
            out.append(f"menu-unlisted {it}  {label}  -- {about}")
    for it in sorted(items):
        out.append(f"menu-kind {it} {ii.get(it, ('', '', '?'))[2]}")
    return out


def section_menu_old(t):
    """The fork's earlier menu inside ui.cpp (MenuItem, MenuGroup)."""
    src = t.read("app/src/ui.cpp")
    code = strip_comments(src)
    groups = [v for v, _ in enum_values(src, "MenuGroup") if v != "Count"]
    m = re.search(r"GroupInfo Groups\[\]\s*=\s*\{(.*?)\n\};", code, re.S)
    ginfo = []
    if m:
        body = m.group(1)
        depth, cur = 0, ""
        for c in body:
            if c == "{":
                depth += 1
                if depth == 1:
                    cur = ""
                    continue
            if c == "}":
                depth -= 1
                if depth == 0:
                    ginfo.append(cur)
                    continue
            if depth >= 1:
                cur += c
    labels = {}
    for mm in re.finditer(r"((?:case MenuItem::\w+:\s*\{?\s*)+)(.*?)(?=case MenuItem::|\bbreak;)", code, re.S):
        lab = re.search(r"\blabel = ([^;]+);", mm.group(2))
        if not lab:
            continue
        its = re.findall(r"MenuItem::(\w+)", mm.group(1))
        lits = literals(lab.group(1))
        for k, it in enumerate(its):
            if lits:
                labels.setdefault(it, lits[k] if len(lits) == len(its) else lits[0])
    abouts = {}
    for mm in re.finditer(r"((?:case MenuItem::\w+:\s*)+)\s*return \{\"([^\"]*)\", \"([^\"]*)\"\}", code):
        for it in re.findall(r"MenuItem::(\w+)", mm.group(1)):
            abouts.setdefault(it, norm(mm.group(2) + " " + mm.group(3)))
    info = {}
    for g, e in zip(groups, ginfo):
        lits = literals(e)
        its = re.findall(r"MenuItem::(\w+)", e.split("}")[0])
        parent = re.findall(r"MenuGroup::(\w+)", e)
        opener = re.findall(r"MenuItem::(\w+)", e.split("}")[-1])
        info[g] = (lits[0], norm(" ".join(lits[1:3])), its, parent[0] if parent else None, opener[0] if opener else None)
    opens = {v[4]: g for g, v in info.items() if v[4]}
    out = []

    def walk_group(g, path, numbers):
        label, about, its, _, _ = info[g]
        for idx, it in enumerate(its, 1):
            num = numbers + [str(idx)]
            if it in opens:
                sub = opens[it]
                out.append(f"menu {'.'.join(num):<8} {' > '.join(path + [info[sub][0]])}  [group {sub}]  -- {info[sub][1]}")
                walk_group(sub, path + [info[sub][0]], num)
            else:
                out.append(f"menu {'.'.join(num):<8} {' > '.join(path + [labels.get(it, it)])}  [{it}]  -- {abouts.get(it, '')}")

    top = [g for g in groups if info.get(g) and info[g][3] is None]
    for idx, g in enumerate(top, 1):
        out.append(f"menu {str(idx):<8} {info[g][0]}  [group {g}]  -- {info[g][1]}")
        walk_group(g, [info[g][0]], [str(idx)])
    return out


def section_views(t):
    src = t.read("app/src/ui.cpp")
    return [f"view {v}" + (f"  -- {c}" if c else "") for v, c in enum_values(src, "View")]


def split_stream(text):
    """The operands of 'a << b << c', outside parentheses and strings."""
    parts, depth, cur, i, quote = [], 0, "", 0, None
    while i < len(text):
        c = text[i]
        if quote:
            cur += c
            if c == "\\":
                cur += text[i + 1]
                i += 1
            elif c == quote:
                quote = None
        elif c in "\"'":
            quote = c
            cur += c
        elif c in "([{":
            depth += 1
            cur += c
        elif c in ")]}":
            depth -= 1
            cur += c
        elif text.startswith("<<", i) and depth == 0:
            parts.append(cur.strip())
            cur = ""
            i += 1
        else:
            cur += c
        i += 1
    parts.append(cur.strip())
    return [p for p in parts if p]


def render_stream(operands):
    """Stream operands as the text they build; keys as <Name>."""
    out = ""
    for part in operands:
        m = re.match(r"keyText\(Key::(\w+)\)$", part)
        if m:
            out += "<" + m.group(1) + ">"
        elif part.startswith('"'):
            out += "".join(literals(part))
        elif part.startswith("'"):
            out += part.strip("'")
        else:
            out += "{" + part + "}"
    return out


HINT_RE = re.compile(r"(?:^|\s)(?:Menu|Exit|Up/Down|P1|P2|#|\*|0-9|Up|Down):\s")


def section_hints(t):
    out = []
    for f in t.glob("app/src/", (".cpp",)):
        code = strip_comments(t.read(f))
        for m in re.finditer(r"\b(quickKeys|modeKeys)\s*<<([^;]*);", code):
            out.append(f"hint {m.group(1)}: " + render_stream(split_stream(m.group(2))))
        for lit in literals(code):
            if HINT_RE.search(lit) and len(lit) < 60:
                out.append(f"hint {f.split('/')[-1]}: \"{lit}\"")
    return sorted(set(out))


def section_keys(t):
    out = []
    for f in ("app/src/ui.cpp", "app/src/menu.cpp"):
        if t.has(f):
            out += key_rules(strip_comments(t.read(f)), f.split("/")[-1])
    return out


def section_mode_keys(t):
    src = t.read("services/src/dedicated_mode.cpp")
    if not src:
        return ["mode-key (no dedicated mode)"]
    code = strip_comments(src)
    out = []
    m = re.search(r"KeyUse DedicatedModeState::keyUse\(Key key\) const\s*\{(.*?)\n\}", code, re.S)
    if m:
        body = m.group(1)
        for mm in re.finditer(r"((?:case Key::\w+:\s*)+)(.*?return\s+([^;]+);)", body, re.S):
            for k in re.findall(r"Key::(\w+)", mm.group(1)):
                out.append(f"mode-key {k} -> {norm(mm.group(3))}")
        for mm in re.finditer(r"if \((key >= Key::\w+ && key <= Key::\w+)\)\s*\{\s*return ([^;]+);", body):
            out.append(f"mode-key {norm(mm.group(1))} -> {norm(mm.group(2))}")
    m = re.search(r"KeyUse DedicatedModeState::knobUse\(\) const\s*\{(.*?)\n\}", code, re.S)
    if m:
        out.append("mode-key knob -> " + norm(re.sub(r"^\s*return\s*|;\s*$", "", m.group(1).strip())))
    return sorted(out)


def section_activity(t):
    src = t.read("app/src/ui.cpp")
    code = strip_comments(src)
    out = []
    for m in re.finditer(r"constexpr int (\w*Pages?|HeardPage)\s*=\s*(\d+);", code):
        out.append(f"activity {m.group(1)} = {m.group(2)}")
    for m in re.finditer(r"drawLogFrame\(d,\s*(.*?)\);", code, re.S):
        out.append("activity page frame: " + norm(m.group(1)))
    for f in t.glob("services/include/dmm/services/", ("event_log.h",)):
        for v, c in enum_values(t.read(f), "EventKind"):
            out.append(f"activity event {v}" + (f"  -- {c}" if c else ""))
    return out


def section_console(t):
    out = set()
    files = t.glob("app/src/", (".cpp",)) + t.glob("services/src/", (".cpp",)) + t.glob("boards/", (".cpp",))
    for f in files:
        code = strip_comments(t.read(f))
        root = scan_blocks(code)
        short = f.split("/")[-1]
        # help texts: the help branch's lines and the *Help() functions
        for b in walk(root):
            kind, what = describe(b.header)
            texts = []
            if kind == "if" and re.search(r'command == "help"', what):
                body = code[b.start : b.end]
                for stmt in body.split(";"):
                    texts.append("".join(literals(re.sub(r'log::\w+\("[^"]*"\)', "", stmt))))
            elif kind == "func" and re.search(r"[Hh]elp$", what) and not what.endswith("debugHelp") or (kind == "func" and what.endswith("::debugHelp")):
                texts += literals(code[b.start : b.end])
            elif kind == "func" and what.endswith(("consoleHelp", "receiveHelp")):
                texts += literals(code[b.start : b.end])
            for text in texts:
                if not text:
                    continue
                prefix = ""
                mm = re.match(r"^([\w ]+): (.*)$", text)
                if mm and len(mm.group(1)) < 16:
                    prefix, text = mm.group(1) + ": ", mm.group(2)
                for entry in split_top(text):
                    out.add(f"console-help {short} {prefix}{entry}")
        # the words the parsers match
        for b in walk(root):
            kind, what = describe(b.header)
            if kind != "func" or "command" not in what.lower():
                continue
            body = code[b.start : b.end]
            words = set()
            for m in re.finditer(r'\b\w+\s*==\s*"([^"]*)"|startsWith\(\w+,\s*"([^"]*)"\)|\w+After\(\w+,\s*"([^"]*)"', body):
                words.add(next(g for g in m.groups() if g is not None))
            for w in words:
                out.add(f"console-parse {short} {what}: \"{w}\"")
    return sorted(out)


def section_preferences(t):
    out = []
    for f in t.glob("services/src/", ("preferences.cpp",)):
        src = t.read(f)
        code = strip_comments(src)
        header = strip_comments(t.read(f.replace("services/src/", "services/include/dmm/services/").replace(".cpp", ".h")))
        consts = {}
        for m in re.finditer(r"constexpr std::size_t (\w+)\s*=\s*([^;]+);", header + "\n" + code):
            expr = m.group(2)
            for k, v in sorted(consts.items(), key=lambda kv: -len(kv[0])):
                expr = re.sub(r"\b" + k + r"\b", str(v), expr)
            try:
                consts[m.group(1)] = int(eval(expr, {"__builtins__": {}}))  # numbers and + - only
            except Exception:
                consts[m.group(1)] = expr
        mark = re.search(r"Mark\[\]\s*=\s*\{([^}]*)\}", code)
        if mark:
            out.append(f"prefs {f.split('/')[-1]}: mark " + "".join(re.findall(r"'(.)'", mark.group(1))))
        fields = sorted(((v, k) for k, v in consts.items() if isinstance(v, int) and k.endswith(("At", "End"))), key=lambda x: (x[0], x[1]))
        for v, k in fields:
            out.append(f"prefs record byte {v:3d}: {k}")
        for k in ("PreferencesRecordBytes", "PreferencesFieldBytes"):
            if k in consts:
                out.append(f"prefs {k} = {consts[k]}")
    for f in t.glob("services/include/dmm/services/", (".h",)):
        code = strip_comments(t.read(f))
        m = re.search(r"struct RadioPreferences\s*\{(.*?)\n\};", code, re.S)
        if m:
            for line in m.group(1).split(";"):
                line = norm(line)
                if line and "(" not in line and not line.startswith(("static", "struct", "enum", "}")):
                    out.append("prefs field " + line)
    return out


def inventory(t):
    sections = [("version", section_version(t))]
    sections.append(("sources", section_sources(t)))
    if t.has("app/src/menu.h"):
        sections.append(("menu (release image; number keys open the row at that place)", section_menu_new(t)))
    else:
        sections.append(("menu (in ui.cpp)", section_menu_old(t)))
    sections.append(("views", section_views(t)))
    sections.append(("key hints", section_hints(t)))
    sections.append(("key handling", section_keys(t)))
    sections.append(("dedicated mode keys", section_mode_keys(t)))
    sections.append(("activity pages", section_activity(t)))
    sections.append(("console", section_console(t)))
    sections.append(("preferences record", section_preferences(t)))
    lines = []
    for title, body in sections:
        lines.append(f"## {title}")
        lines += body
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ref")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out")
    args = ap.parse_args()
    text = inventory(Tree(args.repo, args.ref))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
