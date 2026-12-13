#!/usr/bin/env python3
"""PostToolUse hook that nudges when an edit makes a source file or directory too big.

Non-blocking: reports through additionalContext and always exits 0. Fails open:
any error prints nothing. Tuned for near-zero false positives: it only speaks when
this tool call crossed (or noticeably grew past) a limit.
"""
import fnmatch
import itertools
import json
import os
import subprocess
import sys
import tempfile

# Values mirror CLAUDE.md section 3 Signals (source of truth); keep them in sync.
LIMIT_FILE_LINES = 400
GROWTH_LINES = 20
LIMIT_DIR_FILES = 15

SOURCE_EXTENSIONS = {
    ".go", ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".java", ".kt", ".kts",
    ".rs", ".astro", ".vue", ".svelte", ".swift", ".cs", ".rb", ".php",
}
TEST_NAME_PATTERNS = ("*_test.go", "test_*.py", "*_test.py", "*.test.*", "*.spec.*")
GENERATED_NAME_PATTERNS = ("*.pb.go", "*.gen.*", "*_generated.*", "*.min.*", "*.d.ts", "*.bundle.*")
GENERATED_MARKERS = ("Code generated", "DO NOT EDIT", "@generated")
GENERATED_HEAD_LINES = 5
SKIP_SEGMENTS = {
    "test", "tests", "__tests__", "testdata", "vendor", "node_modules", "dist", "build",
    "out", "target", ".next", "coverage", "__pycache__", "migrations", "i18n", "locales",
}


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read().splitlines()


def read_head(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return list(itertools.islice(handle, GENERATED_HEAD_LINES))


def project_root(path, cwd):
    """Root that skip segments are measured from, or None when none is known."""
    if cwd and os.path.normpath(path).startswith(os.path.normpath(cwd) + os.sep):
        return os.path.normpath(cwd)
    directory = os.path.dirname(os.path.normpath(path))
    while True:
        if os.path.exists(os.path.join(directory, ".git")):
            return directory
        parent = os.path.dirname(directory)
        if parent == directory:
            return None
        directory = parent


def is_candidate(path, cwd=None):
    """Eligibility by extension, name and directory segments only; opens no file."""
    name = os.path.basename(path)
    if os.path.splitext(name)[1] not in SOURCE_EXTENSIONS:
        return False
    if any(fnmatch.fnmatch(name, pattern) for pattern in TEST_NAME_PATTERNS + GENERATED_NAME_PATTERNS):
        return False
    directory = os.path.dirname(os.path.normpath(path))
    root = project_root(path, cwd)
    below_root = os.path.relpath(directory, root) if root else directory
    return not SKIP_SEGMENTS.intersection(below_root.split(os.sep))


def has_generated_marker(path):
    try:
        head = read_head(path)
    except OSError:
        return True
    return any(marker in line for line in head for marker in GENERATED_MARKERS)


def is_eligible(path, cwd=None):
    return is_candidate(path, cwd) and not has_generated_marker(path)


def count_lines(text):
    return len(text.splitlines())


def lines_added(tool_name, tool_input):
    """Approximate net lines added from the call input; used only without originalFile."""
    edits = tool_input.get("edits") or [] if tool_name == "MultiEdit" else [tool_input]
    return sum(count_lines(e.get("new_string", "")) - count_lines(e.get("old_string", "")) for e in edits)


def lines_before(tool_name, tool_input, response, created, after):
    """Line count before the call, or None when unknown."""
    if created:
        return 0
    original = response.get("originalFile") if isinstance(response, dict) else None
    if isinstance(original, str):
        return count_lines(original)
    if tool_name == "Write":
        return None
    return after - lines_added(tool_name, tool_input)


def size_warning(path, tool_name, tool_input, response, created):
    after = len(read_lines(path))
    if after <= LIMIT_FILE_LINES:
        return None
    before = lines_before(tool_name, tool_input, response, created, after)
    if before is None or (before > LIMIT_FILE_LINES and after - before < GROWTH_LINES):
        return None
    return (
        f"structure: {os.path.basename(path)} has {after} lines (signal {LIMIT_FILE_LINES}). "
        "Consider splitting by sub-concept; project limits win. If you keep it, say why in risks."
    )


def directory_warning(path, cwd):
    directory = os.path.dirname(path)
    candidates = [p for p in (os.path.join(directory, entry) for entry in os.listdir(directory)) if is_candidate(p, cwd)]
    if len(candidates) < LIMIT_DIR_FILES + 1:
        return None
    count = sum(1 for candidate in candidates if not has_generated_marker(candidate))
    if count != LIMIT_DIR_FILES + 1:
        return None
    return (
        f"structure: {os.path.basename(directory)} now has {count} source files "
        f"(signal {LIMIT_DIR_FILES}). Consider grouping by sub-concept."
    )


def check(payload):
    tool_name = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    path = tool_input.get("file_path")
    cwd = payload.get("cwd")
    if tool_name not in ("Edit", "Write", "MultiEdit") or not path or not is_eligible(path, cwd):
        return None
    response = payload.get("tool_response")
    created = tool_name == "Write" and isinstance(response, dict) and response.get("type") == "create"
    warnings = [size_warning(path, tool_name, tool_input, response, created)]
    if created:
        warnings.append(directory_warning(path, cwd))
    return "\n".join(w for w in warnings if w) or None


def main():
    try:
        message = check(json.load(sys.stdin))
    except Exception:
        return 0
    if message:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}))
    return 0


def selftest():
    failures = []

    def write(root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def lines(count):
        return "x\n" * count

    def edit(path, old_lines, new_lines, cwd=None, response=None):
        return {
            "tool_name": "Edit",
            "tool_input": {"file_path": path, "old_string": lines(old_lines), "new_string": lines(new_lines)},
            "cwd": cwd,
            "tool_response": response,
        }

    def expect(label, payload, warns):
        result = check(payload)
        if bool(result) != warns:
            failures.append(f"{label}: expected warn={warns}, got {result!r}")

    with tempfile.TemporaryDirectory() as root:
        expect("go crosses limit", edit(write(root, "a/svc.go", lines(410)), 1, 21), True)
        expect("py already huge +5", edit(write(root, "a/big.py", lines(2344)), 1, 6), False)
        expect("py already huge +25", edit(write(root, "a/big2.py", lines(2344)), 1, 26), True)
        generated = "// Code generated by x. DO NOT EDIT.\n" + lines(900)
        excluded = [
            ("markdown", "a/doc.md", lines(900)),
            ("test file", "a/foo_test.go", lines(900)),
            ("generated", "a/gen.go", generated),
            ("vendor", "vendor/v.go", lines(900)),
            ("d.ts excluded", "a/types.d.ts", lines(900)),
            ("bundle excluded", "a/app.bundle.js", lines(900)),
        ]
        for name, rel, text in excluded:
            expect(name, edit(write(root, rel, text), 1, 50), False)

        created = {"type": "create"}
        expect("write create of oversize file", {"tool_name": "Write", "tool_input": {
            "file_path": write(root, "a/new.go", lines(410)), "content": lines(410)},
            "tool_response": created}, True)
        expect("read tool ignored", {"tool_name": "Read", "tool_input": {
            "file_path": write(root, "a/read.go", lines(410))}}, False)
        expect("payload without file_path", {"tool_name": "Edit", "tool_input": {}}, False)

        # Skip segments count only below the project root, so a checkout under .../build/ still warns.
        built = os.path.join(root, "build", "proj")
        write(built, ".git/HEAD", "ref\n")
        expect("root under build segment (git marker)", edit(write(built, "svc.go", lines(410)), 1, 21), True)
        expect("root under build segment (cwd)", edit(write(root, "build/c/svc.go", lines(410)), 1, 21,
                                                        cwd=os.path.join(root, "build", "c")), True)
        # Intended: a real out/ directory inside the repo is generated output and is skipped.
        expect("out dir inside repo", edit(write(built, "out/o.go", lines(410)), 1, 21), False)

        # originalFile is exact: the approximate input says +20 (would warn), the real before says it did not grow.
        big = write(root, "a/exact.go", lines(500))
        expect("originalFile exact before", edit(big, 1, 21, response={"originalFile": lines(490)}), False)
        expect("originalFile crosses limit", edit(big, 1, 2, response={"originalFile": lines(399)}), True)
        rewrite = {"tool_name": "Write", "tool_input": {"file_path": big, "content": lines(500)},
                   "tool_response": {"type": "update", "originalFile": lines(100)}}
        expect("write update crossing limit", rewrite, True)
        rewrite["tool_response"] = {"type": "update", "originalFile": lines(490)}
        expect("write update already oversize small growth", rewrite, False)
        rewrite["tool_response"] = {"type": "update", "originalFile": None}
        expect("write update without original", rewrite, False)
        multi = {
            "tool_name": "MultiEdit",
            "tool_input": {
                "file_path": write(root, "a/multi.go", lines(410)),
                "edits": [
                    {"old_string": "x\n", "new_string": lines(11)},
                    {"old_string": "x\n", "new_string": lines(11)},
                ],
            },
        }
        expect("multiedit grows 20 past limit", multi, True)

        crowd = os.path.join(root, "crowd")
        for index in range(LIMIT_DIR_FILES):
            write(crowd, f"f{index}.go", "package x\n")
        for index in (15, 16):
            path = write(crowd, f"f{index}.go", "package x\n")
            payload = {"tool_name": "Write", "tool_input": {"file_path": path, "content": "package x\n"},
                       "tool_response": {"type": "create"}}
            expect(f"dir file {index + 1}", payload, index == 15)

        # A create can trip both signals at once; both messages are joined.
        both_dir = os.path.join(root, "both")
        for index in range(LIMIT_DIR_FILES):
            write(both_dir, f"f{index}.go", "package x\n")
        both_path = write(both_dir, "big.go", lines(410))
        both = check({"tool_name": "Write", "tool_input": {"file_path": both_path, "content": lines(410)},
                      "tool_response": created})
        if not both or "lines (signal" not in both or "source files" not in both:
            failures.append(f"create trips both signals: got {both!r}")

        # Non-source files never reach the marker check; generated files do not count toward the limit.
        docs = os.path.join(root, "docs")
        for index in range(100):
            write(docs, f"n{index}.md", "text\n")
        for index in range(LIMIT_DIR_FILES - 1):
            write(docs, f"s{index}.go", "package x\n")
        for index in range(3):
            write(docs, f"g{index}.go", "// Code generated by x. DO NOT EDIT.\n")
        path = write(docs, "last.go", "package x\n")
        payload = {"tool_name": "Write", "tool_input": {"file_path": path, "content": "package x\n"},
                   "tool_response": {"type": "create"}}
        expect("dir count ignores non-source and generated (at limit)", payload, False)
        path = write(docs, "over.go", "package x\n")
        payload["tool_input"]["file_path"] = path
        expect("dir count crosses limit despite noise", payload, True)

    proc = subprocess.run([sys.executable, os.path.abspath(__file__)], input="{not json",
                          capture_output=True, text=True, timeout=10)
    if proc.returncode != 0 or proc.stdout:
        failures.append(f"malformed JSON: rc={proc.returncode} out={proc.stdout!r}")

    missing = {"tool_name": "Edit", "tool_input": {"file_path": "/nonexistent/dir/svc.go", "old_string": "x", "new_string": "y"}}
    proc = subprocess.run([sys.executable, os.path.abspath(__file__)], input=json.dumps(missing),
                          capture_output=True, text=True, timeout=10)
    if proc.returncode != 0 or proc.stdout:
        failures.append(f"nonexistent path: rc={proc.returncode} out={proc.stdout!r}")

    for failure in failures:
        print("FAIL", failure)
    print("selftest:", "FAILED" if failures else "ok")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv[1:] else main())
