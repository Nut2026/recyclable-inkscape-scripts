"""
This is an automated Inkscape script for you to open any and every file you'd like in Inkscape by pasting filenames.

- Currently only supports files in a single directory - i.e. the directory the script is in, without nesting.
- While this script *hopes* to help you open *a bunch* of files, it recommends you to open at most 50 files...
courtesy of Inkscape freezing.

How to use:
1. Place the script in the directory containing a lot of SVG files you'd like to open.
2. Paste this script as a file into that directory and go `open_in_inkscape.py`
3. Watch as your files get opened in Inkscape, one by one, without you manually selecting each of them, one by one.
"""

import os
import shutil
import subprocess
import sys


INKSCAPE_CANDIDATES = [
    r"C:\Program Files\Inkscape\bin\inkscape.exe",
    r"C:\Program Files (x86)\Inkscape\bin\inkscape.exe",
    "inkscape",
    "inkscape.exe",
]


def find_inkscape() -> str:
    for candidate in INKSCAPE_CANDIDATES:
        if os.path.isabs(candidate) and os.path.isfile(candidate):
            return candidate
        found = shutil.which(candidate)
        if found:
            return found
    print("✗ Inkscape not found.")
    print("Install it, or add inkscape.exe to your PATH.")
    sys.exit(1)


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    answer = input(f"{prompt}{suffix}: ").strip()
    return answer if answer else default


def ask_yes_no(prompt: str, default: bool = True) -> bool:
    d = "Y/n" if default else "y/N"
    answer = input(f"{prompt} [{d}]: ").strip().lower()
    if not answer:
        return default
    return answer in ("y", "yes")


def ask_mode() -> str:
    print("What do you want to open?")
    print("[1] Every .svg in the current folder")
    print("[2] Only specific files I list")
    while True:
        choice = input("Choose [1/2]: ").strip().lower()
        if choice in ("1", "all", "folder"):
            return "folder"
        if choice in ("2", "list", "specific"):
            return "list"
        print("✗ Please enter 1 or 2.")


def ask_file_list() -> list:
    """Read a list of filenames until a blank line is entered."""
    print("\nPaste filenames (one per line, or all on one line).")
    print("Separators allowed: newlines, spaces, commas, tabs.")
    print("Blank line = done.\n")

    names = []
    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip() == "":
            break

        for token in line.replace(",", " ").split():
            token = token.strip()
            if token:
                names.append(token)

    return names


def collect_all_svgs(folder: str) -> list:
    return [
        os.path.join(folder, f)
        for f in sorted(os.listdir(folder))
        if f.lower().endswith(".svg")
        and os.path.isfile(os.path.join(folder, f))
    ]


def collect_from_names(folder: str, names: list) -> tuple:
    """Resolve each name to a file path in `folder`."""
    found, missing = [], []
    for name in names:
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            found.append(path)
        else:
            missing.append(name)
    return found, missing


def main() -> None:
    print("Welcome to open_in_inkscape.py where the script does the manual file open without you doing anything!\n")

    inkscape = find_inkscape()
    folder = os.getcwd()
    print(f"Inkscape: {inkscape}")
    print(f"Folder: {folder}\n")

    mode = ask_mode()
    files = []

    if mode == "folder":
        files = collect_all_svgs(folder)
        if not files:
            print("No .svg files in this folder.")
            return
        print(f"\nFound {len(files)} .svg file(s).")
    else:
        names = ask_file_list()
        if not names:
            print("No filenames provided.")
            return
        found, missing = collect_from_names(folder, names)
        files = found
        print(f"\nResolved {len(found)} of {len(names)} file(s).")
        if missing:
            print("Not found:")
            for n in missing:
                print(f"✗ {n}")
        if not files:
            print("Nothing to open.")
            return

    print("\nFiles to open:")
    for f in files:
        print(f"{os.path.basename(f)}")

    print()
    if not ask_yes_no(f"Open these {len(files)} file(s) in Inkscape?", default=True):
        print("Aborted.")
        return

    if len(files) > 50:
        print(f"\nWARNING: {len(files)} files may freeze or crash Inkscape.")
        print("It's recommended to open at most 50 files.")
        if not ask_yes_no("Continue anyway?", default=False):
            print("Aborted.")
            return

    print("\nLaunching Inkscape...")
    try:
        subprocess.Popen([inkscape] + files)
    except OSError as e:
        print(f"✗ Failed to launch Inkscape: {e}")
        sys.exit(1)

    print("Done.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\Keyboard interrupt detected. Exiting safely...")
        sys.exit(130)
