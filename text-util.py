#!/usr/bin/env python3
"""
text_util.py - A zero-dependency cross-platform CLI utility for text transformation,
analysis, counting, find-and-replace, and batch file renaming.

Copyright (c) 2026 Evioghene Omuabor
"""

import argparse
import platform
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

__version__ = "2.0.0"

# ---------------------------------------------------------------------------
# Cross-Platform Clipboard Helpers (Standard Library Only)
# ---------------------------------------------------------------------------

def copy_to_clipboard(text: str) -> None:
    """Copies text to the system clipboard on macOS, Windows, or Linux."""
    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
        elif system == "Windows":
            subprocess.run(["clip"], input=text.encode("utf-16le"), check=True)
        else:
            if shutil.which("wl-copy"):
                subprocess.run(["wl-copy"], input=text.encode("utf-8"), check=True)
            elif shutil.which("xclip"):
                subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode("utf-8"), check=True)
            elif shutil.which("xsel"):
                subprocess.run(["xsel", "--clipboard", "--input"], input=text.encode("utf-8"), check=True)
            else:
                raise RuntimeError("No clipboard utility found (install wl-clipboard, xclip, or xsel).")
    except Exception as exc:
        print(f"Clipboard copy failed: {exc}", file=sys.stderr)
        sys.exit(1)

def paste_from_clipboard() -> str:
    """Reads text from the system clipboard on macOS, Windows, or Linux."""
    system = platform.system()
    try:
        if system == "Darwin":
            return subprocess.check_output(["pbpaste"]).decode("utf-8")
        elif system == "Windows":
            output = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command", "Get-Clipboard"]
            ).decode("utf-8")
            return output.rstrip("\r\n")
        else:
            if shutil.which("wl-paste"):
                return subprocess.check_output(["wl-paste", "--no-newline"]).decode("utf-8")
            elif shutil.which("xclip"):
                return subprocess.check_output(["xclip", "-selection", "clipboard", "-o"]).decode("utf-8")
            elif shutil.which("xsel"):
                return subprocess.check_output(["xsel", "--clipboard", "--output"]).decode("utf-8")
            else:
                raise RuntimeError("No clipboard utility found (install wl-clipboard, xclip, or xsel).")
    except Exception as exc:
        print(f"Clipboard paste failed: {exc}", file=sys.stderr)
        sys.exit(1)

# ---------------------------------------------------------------------------
# Text Analysis & Counting Functions
# ---------------------------------------------------------------------------

def get_text_stats(text: str) -> str:
    """Returns a formatted summary of character, space, special character, and word counts."""
    total_chars = len(text)
    spaces = sum(1 for c in text if c.isspace())
    chars_no_spaces = total_chars - spaces
    letters = sum(1 for c in text if c.isalpha())
    digits = sum(1 for c in text if c.isdigit())
    # Special characters: anything that is not alphanumeric and not whitespace
    special_chars = sum(1 for c in text if not c.isalnum() and not c.isspace())
    words = len(text.split())
    lines = len(text.splitlines()) if text else 0

    return (
        f"Total characters      : {total_chars}\n"
        f"Characters (no spaces): {chars_no_spaces}\n"
        f"Letters               : {letters}\n"
        f"Digits                : {digits}\n"
        f"Spaces / Whitespace   : {spaces}\n"
        f"Special characters    : {special_chars}\n"
        f"Words                 : {words}\n"
        f"Lines                 : {lines}"
    )

def count_occurrences(text: str, target: str, ignore_case: bool = False, whole_word: bool = False) -> int:
    """Counts occurrences of a substring, character, or whole word in text."""
    flags = re.IGNORECASE if ignore_case else 0
    escaped = re.escape(target)
    pattern = rf"\b{escaped}\b" if whole_word else escaped
    return len(re.findall(pattern, text, flags=flags))

# ---------------------------------------------------------------------------
# Text Splitting, Find/Replace & Case Conversion Functions
# ---------------------------------------------------------------------------

def split_words(text: str) -> list[str]:
    """Splits camelCase, PascalCase, snake_case, kebab-case, and spaced text into words."""
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", text)
    text = re.sub(r"[^a-zA-Z0-9]+", " ", text)
    return [w for w in text.strip().split() if w]

def to_snake(text: str) -> str:
    return "_".join(w.lower() for w in split_words(text))

def to_constant(text: str) -> str:
    return "_".join(w.upper() for w in split_words(text))

def to_kebab(text: str) -> str:
    return "-".join(w.lower() for w in split_words(text))

def to_camel(text: str) -> str:
    words = split_words(text)
    if not words:
        return ""
    return words[0].lower() + "".join(w.capitalize() for w in words[1:])

def to_pascal(text: str) -> str:
    return "".join(w.capitalize() for w in split_words(text))

def to_slug(text: str) -> str:
    """Creates a URL-safe ASCII slug (strips accents, punctuation, lowercases, hyphenates)."""
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", normalized).strip("-")
    return cleaned.lower()

def apply_find_replace(text: str, find_str: str, replace_str: str, ignore_case: bool = False, use_regex: bool = False) -> str:
    """Replaces occurrences of find_str with replace_str."""
    flags = re.IGNORECASE if ignore_case else 0
    pattern = find_str if use_regex else re.escape(find_str)
    # Use a lambda so backslashes in replace_str aren't misinterpreted when use_regex=False
    if use_regex:
        return re.sub(pattern, replace_str, text, flags=flags)
    return re.sub(pattern, lambda _: replace_str, text, flags=flags)

def transform_text(text: str, args: argparse.Namespace) -> str:
    """Applies find/replace, cleanup modifiers, and case conversion."""
    # 1. Find & Replace (runs first so case conversion can format the result if combined)
    if args.replace is not None:
        find_str, replace_str = args.replace
        text = apply_find_replace(
            text,
            find_str,
            replace_str,
            ignore_case=args.ignore_case,
            use_regex=args.regex,
        )

    # 2. Trim whitespace
    if args.trim:
        text = " ".join(text.split())

    # 3. Case conversion
    if args.upper:
        result = text.upper()
    elif args.lower:
        result = text.lower()
    elif args.title:
        result = text.title()
    elif args.sentence:
        result = text.capitalize()
    elif args.snake:
        result = to_snake(text)
    elif args.camel:
        result = to_camel(text)
    elif args.pascal:
        result = to_pascal(text)
    elif args.kebab:
        result = to_kebab(text)
    elif args.constant:
        result = to_constant(text)
    elif args.slug:
        result = to_slug(text)
    else:
        result = text

    # 4. Reverse
    if args.reverse:
        result = result[::-1]

    return result

# ---------------------------------------------------------------------------
# Batch File Renaming
# ---------------------------------------------------------------------------

def handle_rename(paths: list[str], args: argparse.Namespace) -> None:
    """Renames files on disk while keeping their original file extensions intact."""
    for raw_path in paths:
        path = Path(raw_path)
        if not path.exists():
            print(f"Error: File not found -> {raw_path}", file=sys.stderr)
            continue

        new_stem = transform_text(path.stem, args)
        if not new_stem:
            print(f"Skipped (empty resulting name): {path.name}", file=sys.stderr)
            continue

        new_path = path.with_name(f"{new_stem}{path.suffix}")

        if new_path == path:
            print(f"Unchanged: {path.name}")
            continue

        if new_path.exists():
            print(f"Skipped (target already exists): {new_path.name}", file=sys.stderr)
            continue

        path.rename(new_path)
        print(f"Renamed: {path.name} -> {new_path.name}")

# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="text-util",
        description="Transform text cases, inspect character/word counts, find & replace, or rename files.",
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")

    # Primary Case Flags
    case_group = parser.add_mutually_exclusive_group()
    case_group.add_argument("-u", "--upper", action="store_true", help="Convert to UPPERCASE")
    case_group.add_argument("-l", "--lower", action="store_true", help="Convert to lowercase")
    case_group.add_argument("-t", "--title", action="store_true", help="Convert to Title Case")
    case_group.add_argument("-s", "--sentence", action="store_true", help="Convert to Sentence case")
    case_group.add_argument("--snake", action="store_true", help="Convert to snake_case")
    case_group.add_argument("--camel", action="store_true", help="Convert to camelCase")
    case_group.add_argument("--pascal", action="store_true", help="Convert to PascalCase")
    case_group.add_argument("--kebab", action="store_true", help="Convert to kebab-case")
    case_group.add_argument("--constant", action="store_true", help="Convert to CONSTANT_CASE")
    case_group.add_argument("--slug", action="store_true", help="Convert to url-safe-slug")

    # Inspection & Counting Flags
    inspect_group = parser.add_argument_group("inspection & counting")
    inspect_group.add_argument(
        "--stats",
        action="store_true",
        help="Show total characters, spaces, special characters, letters, digits, words, and lines",
    )
    inspect_group.add_argument(
        "--count",
        metavar="TARGET",
        help="Count occurrences of a character, substring, or word",
    )
    inspect_group.add_argument(
        "-w", "--word",
        action="store_true",
        help="Match whole words only when used with --count",
    )

    # Find & Replace Flags
    replace_group = parser.add_argument_group("find & replace")
    replace_group.add_argument(
        "--replace",
        nargs=2,
        metavar=("FIND", "REPLACE"),
        help="Replace all occurrences of FIND with REPLACE",
    )
    replace_group.add_argument(
        "-i", "--ignore-case",
        action="store_true",
        help="Make --count and --replace case-insensitive",
    )
    replace_group.add_argument(
        "--regex",
        action="store_true",
        help="Treat FIND in --replace as a regular expression",
    )

    # Modifiers
    parser.add_argument("--trim", action="store_true", help="Collapse extra spaces/newlines")
    parser.add_argument("--reverse", action="store_true", help="Reverse the resulting string")

    # Input / Output Modes
    parser.add_argument("-p", "--paste", action="store_true", help="Read input from system clipboard")
    parser.add_argument("-c", "--copy", action="store_true", help="Copy output to system clipboard")
    parser.add_argument("-r", "--rename", action="store_true", help="Rename given file paths")
    parser.add_argument("text", nargs="*", help="Input text or file paths (when using --rename)")

    args = parser.parse_args()

    # Mode 1: File Renaming (works with --replace + case flags too!)
    if args.rename:
        if not args.text:
            print("Error: Provide at least one file path to rename.", file=sys.stderr)
            sys.exit(1)
        handle_rename(args.text, args)
        return

    # Resolve Input Text (Priority: --paste -> Stdin Pipe -> CLI Text)
    if args.paste:
        input_text = paste_from_clipboard()
    elif not sys.stdin.isatty():
        input_text = sys.stdin.read().rstrip("\r\n")
    elif args.text:
        input_text = " ".join(args.text)
    else:
        parser.print_help()
        sys.exit(1)

    # Mode 2: Full Text Breakdown (--stats)
    if args.stats:
        output_text = get_text_stats(input_text)
        if args.copy:
            copy_to_clipboard(output_text)
        print(output_text)
        return

    # Mode 3: Count Specific Character / Substring / Word (--count)
    if args.count is not None:
        matches = count_occurrences(
            input_text,
            args.count,
            ignore_case=args.ignore_case,
            whole_word=args.word,
        )
        output_text = str(matches)
        if args.copy:
            copy_to_clipboard(output_text)
        print(output_text)
        return

    # Mode 4: Text Transformation (Find/Replace + Case Conversion)
    output_text = transform_text(input_text, args)

    if args.copy:
        copy_to_clipboard(output_text)

    print(output_text)

if __name__ == "__main__":
    main()
