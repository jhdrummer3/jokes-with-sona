#!/usr/bin/env python3
"""Turns the jokes in jokes/*.txt into src/joke_data.nvgt for Jokes with Sona.

The jokes are built into the program (Android has no loose files), so run this
after changing any joke file:  python3 tools/make_data.py
It stops with a list when a joke is repeated, when a line has more than one |,
or when a file's first line is missing. See jokes/README.txt for the format.
"""

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHO = {"kids": 0, "family": 1, "adult": 2}
# The order the categories show in the app: kids first, grown-ups last.
ORDER = ["knock", "animals", "school", "food", "riddles", "holidays", "dad", "oneliners",
         "science", "tech", "work", "doctor", "sports", "musicians", "genres", "words", "redneck", "marriage", "aging", "bar", "grownup", "bedroom"]


def clean(text):
    text = text.strip()
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("—", ", "), ("–", "-")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text)


def key(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def nvgt(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    cats = {}
    problems = []
    seen = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "jokes", "*.txt"))):
        name = os.path.basename(path)
        if name == "README.txt":
            continue
        lines = open(path, encoding="utf-8").read().split("\n")
        head = lines[0]
        if not head.startswith("#") or head.count("|") != 3:
            problems.append(f"{name}: the first line must be # id | name | who | about")
            continue
        cid, cname, who, about = [clean(p) for p in head[1:].split("|")]
        if who not in WHO:
            problems.append(f"{name}: who must be kids, family or adult, not {who}")
            continue
        jokes = []
        for n, line in enumerate(lines[1:], 2):
            line = clean(line)
            if not line or line.startswith("#"):
                continue
            if line.count("|") > 1:
                problems.append(f"{name} line {n}: more than one |")
                continue
            setup, _, punch = (p.strip() for p in line.partition("|"))
            if not setup:
                problems.append(f"{name} line {n}: nothing before the |")
                continue
            if "|" in line and not punch:
                problems.append(f"{name} line {n}: nothing after the |")
                continue
            # A repeat is the same setup, or the same whole joke, anywhere in the book.
            k = key(setup) if cid != "knock" else "knock" + key(setup)
            if k in seen:
                problems.append(f"{name} line {n}: repeats {seen[k]}: {setup}")
                continue
            seen[k] = f"{name} line {n}"
            # The same punchline under a new question is a repeat too.
            pk = "punch" + key(punch)
            if punch and len(pk) > 14:
                if pk in seen:
                    problems.append(f"{name} line {n}: same punchline as {seen[pk]}: {punch}")
                    continue
                seen[pk] = f"{name} line {n}"
            jokes.append((setup, punch))
        if cid in cats:
            problems.append(f"{name}: category id {cid} is used twice")
        cats[cid] = (cname, WHO[who], about, jokes)
    missing = [c for c in ORDER if c not in cats] + [c for c in cats if c not in ORDER]
    if missing:
        problems.append("categories missing from ORDER or from the files: " + ", ".join(missing))
    if problems:
        print("\n".join(problems))
        sys.exit(1)

    out = ["// Made by tools/make_data.py from jokes/*.txt. Do not change this file by hand:",
           "// change the joke files and run python3 tools/make_data.py again.", "",
           "void load_jokes() {"]
    total = 0
    for cid in ORDER:
        cname, who, about, jokes = cats[cid]
        out.append(f"\tadd_category({nvgt(cid)}, {nvgt(cname)}, {who}, {nvgt(about)});")
        for setup, punch in jokes:
            out.append(f"\tj({nvgt(setup)}, {nvgt(punch)});")
        total += len(jokes)
    out.append("}")
    out.append(f"const int JOKES_MADE = {total};")
    with open(os.path.join(ROOT, "src", "joke_data.nvgt"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    by_who = {0: 0, 1: 0, 2: 0}
    for cname, who, about, jokes in cats.values():
        by_who[who] += len(jokes)
    print(f"{total} jokes in {len(cats)} categories: {by_who[0]} for kids, {by_who[1]} for the family, {by_who[2]} for grown-ups.")


if __name__ == "__main__":
    main()
