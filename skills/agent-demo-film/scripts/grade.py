"""Grades one take against a rules file and writes <take>/replies.txt.

    python grade.py <take-dir> --rules rules.json

Reads replies from turn-<k>.jsonl (stream-json, from run_take.sh) or, for a take restored
from Claude Code's session store, from session.jsonl. A mechanical floor, not a judge:
read every reply yourself as well.

rules.json (copy examples/samatva-vent/rules.json and edit), every key optional:
- skill: a Skill tool call whose input names this must run and not be denied
- max_sentences, max_words, max_questions: per-reply caps
- forbidden: {category: [regex, ...]}, matched against the lowercased reply
- new_words_only_if_user_said: [regex, ...], flagged unless the user's own turn matches too

Exits 0 on PASS, 1 on FAIL.
"""

import argparse
import json
import re
import sys
from pathlib import Path


def stream_turns(take):
    replies, fired = [], []
    for path in sorted(take.glob("turn-*.jsonl"), key=lambda p: int(p.stem.split("-")[1])):
        reply, used, denied = "", set(), set()
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "assistant":
                for block in ev.get("message", {}).get("content", []):
                    if block.get("type") == "tool_use" and block.get("name") == "Skill":
                        used.add((block.get("id"), json.dumps(block.get("input", {}))))
            if ev.get("type") == "result":
                reply = (ev.get("result") or "").strip()
                denied = {d.get("tool_use_id") for d in ev.get("permission_denials") or []}
        replies.append(reply)
        fired.append([inp for tid, inp in used if tid not in denied])
    return replies, fired


def session_turns(path):
    replies, fired = [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        ev = json.loads(line)
        msg = ev.get("message") or {}
        if ev.get("type") == "user" and isinstance(msg.get("content"), str) and not ev.get("isMeta"):
            replies.append("")
            fired.append([])
        elif ev.get("type") == "assistant" and replies:
            for block in msg.get("content", []):
                if block.get("type") == "text" and block["text"].strip():
                    replies[-1] = block["text"].strip()
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    fired[-1].append(json.dumps(block.get("input", {})))
    return replies, fired


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("take")
    ap.add_argument("--rules", required=True)
    args = ap.parse_args()
    take = Path(args.take)
    rules = json.loads(Path(args.rules).read_text(encoding="utf-8"))
    user = [t for t in (take / "turns.txt").read_text(encoding="utf-8").split("\0") if t]
    if (take / "session.jsonl").exists():
        replies, fired = session_turns(take / "session.jsonl")
    else:
        replies, fired = stream_turns(take)

    ok, lines = True, []
    for i, reply in enumerate(replies):
        low, said = reply.lower(), (user[i].lower() if i < len(user) else "")
        problems = []
        if "max_sentences" in rules and len(sentences(reply)) > rules["max_sentences"]:
            problems.append(f"{len(sentences(reply))} sentences")
        if "max_words" in rules and len(reply.split()) > rules["max_words"]:
            problems.append(f"{len(reply.split())} words")
        if "max_questions" in rules and reply.count("?") > rules["max_questions"]:
            problems.append(f"{reply.count('?')} questions")
        for cat, pats in rules.get("forbidden", {}).items():
            problems += [f"{cat}:{p}" for p in pats if re.search(p, low)]
        for p in rules.get("new_words_only_if_user_said", []):
            if re.search(p, low) and not re.search(p, said):
                problems.append(f"new word:{p}")
        ok = ok and not problems
        lines += [f"turn {i + 1} | {'ok' if not problems else 'FAIL ' + ', '.join(problems)}",
                  f"  user: {user[i] if i < len(user) else ''}",
                  f"  reply: {reply}"]
    if rules.get("skill"):
        hit = any(rules["skill"] in inp for turn in fired for inp in turn)
        ok = ok and hit
        lines.append(f"skill {rules['skill']}: {'fired' if hit else 'FAIL, never fired (or was denied)'}")
    lines.append(f"verdict: {'PASS' if ok else 'FAIL'}")
    (take / "replies.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
