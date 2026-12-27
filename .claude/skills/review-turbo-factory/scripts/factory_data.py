#!/usr/bin/env python3
"""Collect the evidence for a Turbo factory review from Claude Code transcripts and git.

Usage:
  factory_data.py find    --start TS --end TS --out sessions.json
  factory_data.py extract --start TS --end TS --out-dir DIR (--sessions sessions.json | PATH ...)
  factory_data.py gates   --start TS --end TS --sessions sessions.json --out gates.json
  factory_data.py fields  --sessions sessions.json FIELDS.txt ...
  factory_data.py growth  --start TS

Timestamps are UTC, such as 2026-01-31T17:00:00Z.
"""

import argparse
import collections
import glob
import json
import os
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

# Sessions of these skills review or apply factory output, so they are not under review.
EXCLUDED = {"review-turbo-factory", "apply-turbo-handoffs"}
# Throwaway locations: sessions started here are trials, not work.
SCRATCH = ("/tmp/", "/private/tmp/", "/var/folders/", "/private/var/folders/")
# Long turns keep their opening and their operative ending.
HEAD, TAIL = 4000, 2000
# From these skills on, the assistant's text shows how outside findings were handled.
LANDING = re.compile(r"\b(resolve-pr-feedback|land-pr)$")
# Threads only wait on child processes: the sandbox blocks process pools.
WORKERS = 6
# A section below this size, or grown by less, is no trim candidate.
SECTION_WORDS, GROWTH_WORDS = 1000, 200

BASE = re.compile(r"\s*Base directory for this skill: ([^\n]+)")
COMMAND = re.compile(r"<command-name>/?([^<]+)</command-name>")
RELOADED = re.compile(r"Skill /turbo:([\w-]+) (?:was loaded earlier|is already loaded)")
SHIPPED = re.compile(r"(?:^|/)claude/skills/[^/]+$|/plugins/(?:.*/)?turbo/(?:.*/)?skills/[^/]+$")
STAMP = re.compile(rb'"timestamp":"([^"]+)"')
UUID = re.compile(rb'"uuid":"([^"]+)"')


def second(stamp):
    """Cut a timestamp to whole seconds, so stamps with and without fractions compare."""
    return stamp[:19]


def locate(path):
    """Return the transcript's current path; it moves when its session leaves a worktree."""
    if os.path.exists(path):
        return path
    projects = os.path.dirname(os.path.dirname(path))
    found = glob.glob(os.path.join(projects, "*", os.path.basename(path)))
    if not found:
        sys.exit(f"transcript not found under {projects}: {os.path.basename(path)}")
    return found[0]


def open_transcript(path):
    try:
        return open(path, "rb")
    except FileNotFoundError:
        return open(locate(path), "rb")


def records(path, needles=None):
    """Yield the main conversation's records, parsing only lines holding a needle when given."""
    with open_transcript(path) as lines:
        for line in lines:
            if needles and not any(n in line for n in needles):
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            # Other types repeat conversation content, such as the harness's copies of its requests.
            if isinstance(rec, dict) and rec.get("type") in ("user", "assistant", "attachment") and not rec.get("isSidechain"):
                yield rec


def flatten(content):
    if isinstance(content, str):
        return content.strip()
    parts = [p.get("text") or "" for p in content or [] if isinstance(p, dict) and p.get("type") == "text"]
    return "\n".join(p for p in parts if p).strip()


def body(rec):
    return (rec.get("message") or {}).get("content")


def tool_uses(rec, name):
    content = body(rec)
    for part in content if isinstance(content, list) else []:
        if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == name:
            yield part


def loaded_skill(text):
    """Return (name, is a shipped Turbo skill) for a record that loads a skill, else None."""
    if m := BASE.match(text):
        folder = m.group(1).strip().rstrip("/")
        return os.path.basename(folder), bool(SHIPPED.search(folder))
    if text.startswith("<command-") and (m := COMMAND.search(text)):
        name = m.group(1).strip()
        return name.removeprefix("turbo:"), name.startswith("turbo:")
    if m := RELOADED.match(text):
        return m.group(1), True
    return None


def session_id(path):
    return os.path.basename(path).removesuffix(".jsonl")


def load_sessions(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# --- find ---


def scan(path, start, end):
    first = last = cwd = None
    opening = closing = None
    active = False
    size = 0
    with open_transcript(path) as lines:
        for line in lines:
            size += len(line)
            if m := STAMP.search(line):
                stamp = m.group(1).decode()
                first, last = first or stamp, stamp
                active = active or start <= second(stamp) <= end
            if b'"type":"user"' in line or b'"type":"assistant"' in line:
                if m := UUID.search(line):
                    opening, closing = opening or m.group(1).decode(), m.group(1).decode()
            if cwd is None and b'"cwd":"' in line:
                try:
                    cwd = json.loads(line).get("cwd")
                except ValueError:
                    pass
    if not active:
        return None
    skills, in_window, excluded = [], [], False
    for rec in records(path, (b"Base directory for this skill: ", b"<command-name>", b"Skill /turbo:")):
        if rec.get("type") != "user" or not (skill := loaded_skill(flatten(body(rec)))):
            continue
        name, shipped = skill
        excluded = excluded or name in EXCLUDED
        if shipped:
            skills.append(name)
            if start <= second(rec.get("timestamp") or "") <= end:
                in_window.append(name)
    return {
        "id": session_id(path), "path": path, "cwd": cwd or "", "first": first, "last": last, "bytes": size,
        "skills": in_window, "any_turbo": bool(skills), "excluded": excluded, "opening": opening, "closing": closing,
    }


def is_continued(session, others):
    """Tell whether a resumed copy holds this whole transcript: a resume keeps the record ids."""
    needle = f'"uuid":"{session["closing"]}"'.encode()
    for other in others:
        if other is session or other["opening"] != session["opening"] or other["bytes"] <= session["bytes"]:
            continue
        with open_transcript(other["path"]) as lines:
            if any(needle in line for line in lines):
                return True
    return False


def cmd_find(args):
    homes = {os.path.expanduser("~/.claude"), os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude")}
    paths = {os.path.realpath(p) for home in homes for p in glob.glob(os.path.join(home, "projects", "*", "*.jsonl"))}
    opens = datetime.fromisoformat(args.start + "+00:00").timestamp()
    left_out = collections.Counter()
    kept = []
    for path in sorted(paths):
        if os.path.getmtime(locate(path)) < opens:
            continue
        session = scan(path, args.start, args.end)
        if session is None:
            continue
        if session["excluded"]:
            left_out["ran an excluded skill"] += 1
        elif not session["any_turbo"]:
            left_out["no shipped Turbo skill"] += 1
        elif (session["cwd"] + "/").startswith(SCRATCH):
            left_out["scratch directory"] += 1
        else:
            kept.append(session)
    sessions = [s for s in kept if not is_continued(s, kept)]
    left_out["continued in a resumed copy"] = len(kept) - len(sessions)
    keys = ("id", "path", "cwd", "first", "last", "skills")
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump([{k: s[k] for k in keys} for s in sessions], fh, indent=1)
    projects = collections.Counter(re.sub(r"/\.claude/worktrees/.*", "", s["cwd"]) for s in sessions)
    print(f"{len(sessions)} sessions in {len(projects)} projects -> {args.out}")
    for project, count in projects.most_common():
        print(f"  {count:4} {project}")
    for reason, count in left_out.items():
        print(f"left out, {reason}: {count}")


# --- extract ---


def elide(text):
    return text if len(text) <= HEAD + TAIL else f"{text[:HEAD]}\n[...]\n{text[-TAIL:]}"


def answers(rec):
    """Return the recorded AskUserQuestion answers as (question, answer, note) triples."""
    result = rec.get("toolUseResult")
    given = result.get("answers") if isinstance(result, dict) else None
    if not isinstance(given, dict):
        return []
    notes = result.get("annotations")
    triples = []
    for question, answer in given.items():
        note = notes.get(question) if isinstance(notes, dict) else None
        note = (note.get("notes") if isinstance(note, dict) else None) or ""
        # A typed answer can leave this placeholder and its words in the notes.
        triples.append((question, note, "") if note and answer == "(notes only)" else (question, str(answer), note))
    return triples


def extract(path, start, end, out):
    def show(stamp, label, text):
        print(f"--- {stamp}{label}\n{elide(text)}\n", file=out)

    state = pending = None
    landing = False
    for rec in records(path):
        kind, stamp = rec.get("type"), rec.get("timestamp") or ""
        if kind not in ("user", "assistant", "attachment"):
            continue
        now = "BEFORE" if second(stamp) < start else "AFTER" if second(stamp) > end else "INSIDE"
        if stamp and now != state:
            state = now
            print(f"=== {state} THE WINDOW from {stamp}\n", file=out)
        if kind == "assistant":
            if text := flatten(body(rec)):
                if landing:
                    show(stamp, " ASSISTANT", text)
                    pending = None
                else:
                    pending = (stamp, text)
            for part in tool_uses(rec, "Skill"):
                call = part.get("input") or {}
                show(stamp, " SKILL CALL", f"{call.get('skill')} {call.get('args') or ''}".strip())
                landing = landing or bool(LANDING.search(str(call.get("skill"))))
            for part in tool_uses(rec, "AskUserQuestion"):
                questions = (part.get("input") or {}).get("questions")
                for q in questions if isinstance(questions, list) else []:
                    options = [f"  - {o.get('label')}: {o.get('description') or ''}" for o in q.get("options") or []]
                    show(stamp, " GATE", "\n".join([q.get("question") or "", *options]))
            continue
        if kind == "attachment":
            queued = rec.get("attachment") or {}
            if queued.get("type") != "queued_command" or (queued.get("origin") or {}).get("kind") != "human":
                continue
            text, human = flatten(queued.get("prompt")), True
        else:
            for question, answer, note in answers(rec):
                show(stamp, " ANSWER", f"{question}\n=> {answer}" + (f" / {note}" if note else ""))
            text = flatten(body(rec))
            # An interruption is the user's act, but its record names no origin.
            human = (rec.get("origin") or {}).get("kind") == "human" or text.startswith("[Request interrupted by user")
        if not text:
            continue
        if skill := loaded_skill(text):
            landing = landing or bool(LANDING.search(skill[0]))
            if not human:
                show(stamp, " SKILL LOADED", skill[0])
                continue
            typed = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
            text = f"/{COMMAND.search(text).group(1).strip()} {typed.group(1) if typed else ''}".strip()
        if human:
            if pending:
                show(pending[0], " ASSISTANT, BEFORE THE TURN BELOW", pending[1])
            show(stamp, " USER", text)
            pending = None
        elif rec.get("isCompactSummary"):
            show(stamp, " COMPACTION SUMMARY", text)


def cmd_extract(args):
    paths = [s["path"] for s in load_sessions(args.sessions)] if args.sessions else args.paths
    os.makedirs(args.out_dir, exist_ok=True)
    if len(paths) == 1:
        target = os.path.join(args.out_dir, session_id(paths[0]) + ".txt")
        with open(target, "w", encoding="utf-8") as out:
            extract(paths[0], args.start, args.end, out)
        print(f"{os.path.getsize(target) // 1000:5} kB {target}")
        return

    def one(path):
        command = [sys.executable, os.path.abspath(__file__), "extract", "--start", args.start, "--end", args.end,
                   "--out-dir", args.out_dir, path]
        return path, subprocess.run(command, capture_output=True, text=True)

    failed = 0
    with ThreadPoolExecutor(WORKERS) as pool:
        for path, run in pool.map(one, paths):
            failed += run.returncode != 0
            print(run.stdout.rstrip() if run.returncode == 0 else f"FAILED {path}: {run.stderr.strip()[-300:]}")
    if failed:
        sys.exit(f"{failed} of {len(paths)} extracts failed")


# --- gates ---


def recommended(label):
    return bool(re.search(r"\(Recommended\)", label, re.I))


def plain(label):
    return re.sub(r"\s*\(Recommended\)", "", label, flags=re.I).strip()


def session_gates(session, start, end):
    asked, gates = {}, []
    for rec in records(session["path"], (b'"AskUserQuestion"', b'"answers"')):
        for part in tool_uses(rec, "AskUserQuestion"):
            asked[part.get("id")] = (rec.get("timestamp") or "", (part.get("input") or {}).get("questions"))
        given = {question: (answer, note) for question, answer, note in answers(rec)}
        content = body(rec)
        for part in content if given and isinstance(content, list) else []:
            stamp, questions = asked.get(part.get("tool_use_id") if isinstance(part, dict) else None, ("", None))
            if not isinstance(questions, list) or not start <= second(stamp) <= end:
                continue
            waited = datetime.fromisoformat(second(rec["timestamp"])) - datetime.fromisoformat(second(stamp))
            for q in questions:
                labels = [o.get("label") or "" for o in q.get("options") or []]
                options, picks = [plain(o) for o in labels], [plain(o) for o in labels if recommended(o)]
                answer, note = given.get(q.get("question"), ("", ""))
                answer = plain(answer)
                gates.append({
                    "session": session["id"], "cwd": session["cwd"], "asked": stamp, "minutes": round(waited.total_seconds() / 60, 1),
                    "question": q.get("question"), "options": options, "recommended": ", ".join(picks) or None,
                    "answer": answer, "note": note, "outcome": outcome(answer, picks, options, q.get("multiSelect")),
                })
    return gates


def outcome(answer, picks, options, multiple):
    if answer.lower().startswith("get a second opinion"):
        return "second opinion"
    if not picks:
        return "no recommendation"
    chosen, rest = {answer} & set(options), "" if answer in options else answer
    if multiple:
        # The picked labels arrive joined by commas, which a label can hold as well.
        for option in sorted(options, key=len, reverse=True):
            if option and option in rest:
                chosen.add(option)
                rest = rest.replace(option, "", 1)
    if rest.strip(", "):
        return "typed"
    return "taken" if chosen == set(picks) or (not multiple and chosen <= set(picks)) else "other option"


def cmd_gates(args):
    gates = [g for s in load_sessions(args.sessions) for g in session_gates(s, args.start, args.end)]
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(gates, fh, indent=1)
    print(f"{len(gates)} questions in {len({g['session'] for g in gates})} sessions -> {args.out}")
    print(dict(collections.Counter(g["outcome"] for g in gates)))
    groups = collections.defaultdict(list)
    for g in gates:
        groups[g["recommended"] or "none, first option " + (g["options"] or ["?"])[0]].append(g)
    rare = []
    print("\nrecommended option | questions | sessions | taken | median wait | waits over 20 min | other answers")
    for label, group in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        sessions = {g["session"] for g in group}
        if len(sessions) < 3:
            rare.append(len(group))
            continue
        waits = [g["minutes"] for g in group]
        other = collections.Counter(g["answer"][:50] for g in group if g["outcome"] != "taken")
        print(f"{label[:60]} | {len(group)} | {len(sessions)} | {sum(g['outcome'] == 'taken' for g in group)} | "
              f"{statistics.median(waits):.1f} |{sum(w > 20 for w in waits)} | {other.most_common(4)}")
    print(f"not listed, seen in fewer than 3 sessions: {sum(rare)} questions in {len(rare)} groups")


# --- fields ---


ROUTE = "(plan file|direct|none)"
CLOSE_OUT = "(full|review fixes|quick|plain commit|none)"
FIELD_VALUES = {
    "route": f"{ROUTE}→{ROUTE}",
    "plan file": r"none|written earlier|written( earlier)?, review changed \d+ decisions?",
    "survey": "none|changed a decision|no effect",
    "QA": f"{CLOSE_OUT}→{CLOSE_OUT}|plan-governed→full|typed→{CLOSE_OUT}",
    "gates against": r"other choice \d+, second opinion \d+",
    "stalls": r"\d+",
    "escapes": r"unreviewed \d+, fix round \d+, covered \d+, gap \d+, unknown \d+",
    "judgment": "too heavy|proportionate|too light|no path",
}


def cmd_fields(args):
    known = {s["id"][:8] for s in load_sessions(args.sessions)}
    values, totals, nonzero = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
    seen, bad, changed = set(), [], 0
    for path in args.files:
        try:
            with open(path, encoding="utf-8") as fh:
                lines = [line.strip() for line in fh if line.strip()]
        except FileNotFoundError:
            bad.append(f"{path}: missing")
            continue
        for line in lines:
            sid, *pairs = line.split(" | ")
            fields = dict(p.split(": ", 1) for p in pairs if ": " in p)
            wrong = [k for k, allowed in FIELD_VALUES.items() if not re.fullmatch(allowed, fields.get(k, ""))]
            reason = ("unknown session" if sid not in known else "second line for this session" if sid in seen
                      else "value of " + ", ".join(wrong) if wrong else None)
            if reason:
                bad.append(f"{path}: {reason}: {line[:160]}")
                continue
            seen.add(sid)
            judged = fields["judgment"] != "no path"
            for key in ("route", "plan file", "survey", "QA", "judgment"):
                value = re.sub(r"changed (?!0 )\d+ decisions?", "changed 1 or more decisions", fields[key])
                values[key][value] += judged or key == "judgment"
            if m := re.search(r"changed (\d+)", fields["plan file"]):
                changed += int(m.group(1))
            for key in ("gates against", "stalls", "escapes"):
                for name, count in re.findall(r"([a-z][a-z ]*?) (\d+)", f"{key} {fields[key]}"):
                    totals[name] += int(count)
                    nonzero[name] += int(count) > 0
    print(f"{len(seen)} of {len(known)} sessions have a field line; {len(seen) - values['judgment']['no path']} had a path to judge")
    for key, counter in values.items():
        print(f"{key}: " + ", ".join(f"{v} {n}" for v, n in counter.most_common() if n))
    print(f"decisions changed by plan review: {changed}")
    for name, count in totals.items():
        print(f"{name}: {count} in {nonzero[name]} sessions")
    for problem in bad:
        print("UNREADABLE", problem)
    if known - seen:
        print("NO FIELD LINE", " ".join(sorted(known - seen)))


# --- growth ---


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def sections(text):
    """Count words per `## ` section, ignoring headings inside fenced blocks."""
    counts, current, fence = collections.Counter(), "", None
    for line in text.splitlines():
        if m := re.match(r"\s*(`{3,}|~{3,})(.*)", line):
            if fence is None:
                fence = m.group(1)
            elif m.group(1).startswith(fence) and not m.group(2).strip():
                fence = None
        elif fence is None and line.startswith("## "):
            # A renumbered step keeps its title and stays the same section.
            current = re.sub(r"^(Step|Phase) \d+: ", "", line[3:].strip())
        counts[current] += len(line.split())
    return counts


def cmd_growth(args):
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    base = git("log", "-1", "--format=%H", f"--before={args.start}Z", "HEAD").strip()
    if not base:
        sys.exit("no commit precedes the window")
    before = set(git("ls-tree", "-r", "--name-only", base).splitlines())
    print(f"base {base[:7]}, HEAD {git('rev-parse', '--short', 'HEAD').strip()}")

    def report(path, section, old, new):
        def words(ref):
            # Absent when a commit inside the window deleted the file and a later one restored it.
            if not git("ls-tree", ref, "--", path):
                return 0
            text = git("show", f"{ref}:{path}")
            return sections(text)[section] if section else len(text.split())

        steps = []
        for commit in git("log", "--reverse", "--format=%h", f"{base}..HEAD", "--", path).split():
            if delta := words(commit) - words(f"{commit}^"):
                steps.append(f"{commit} {delta:+}")
        print(f"{path}{' ## ' + section if section else ''}: {old} -> {new} ({', '.join(steps)})")

    for path in git("ls-tree", "-r", "--name-only", "HEAD").splitlines():
        if path not in before:
            continue
        skill = re.match(r"claude/skills/[^/]+/(SKILL|references/[^/]+)\.md$", path)
        in_skills = re.match(r"(claude|codex)/skills/", path)
        instruction = not in_skills and (
            os.path.basename(path) in ("CLAUDE.md", "AGENTS.md", "ADDITIONS.md", "SKILL-CONVENTIONS.md")
            or path.endswith("docs/edition-divergences.md"))
        if not skill and not instruction:
            continue
        old, new = git("show", f"{base}:{path}"), git("show", f"HEAD:{path}")
        if old == new:
            continue
        if instruction and len(new.split()) - len(old.split()) >= GROWTH_WORDS:
            report(path, None, len(old.split()), len(new.split()))
        if skill:
            was = sections(old)
            for name, count in sections(new).items():
                if name and name in was and count >= SECTION_WORDS and count - was[name] >= GROWTH_WORDS:
                    report(path, name, was[name], count)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    parsers = {name: commands.add_parser(name) for name in ("find", "extract", "gates", "fields", "growth")}
    for name in ("find", "extract", "gates", "growth"):
        parsers[name].add_argument("--start", required=True, type=second)
    for name in ("find", "extract", "gates"):
        parsers[name].add_argument("--end", required=True, type=second)
    for name in ("find", "gates"):
        parsers[name].add_argument("--out", required=True)
    for name in ("extract", "gates", "fields"):
        parsers[name].add_argument("--sessions", required=name != "extract")
    parsers["extract"].add_argument("--out-dir", required=True)
    parsers["extract"].add_argument("paths", nargs="*")
    parsers["fields"].add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.command == "extract" and bool(args.sessions) == bool(args.paths):
        parser.error("extract takes either --sessions or transcript paths")
    globals()[f"cmd_{args.command}"](args)


if __name__ == "__main__":
    main()
