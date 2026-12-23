"""Count how much of each image is matched, named and described.

    uv run --frozen python tools/progress.py [--write]

Functions come from build/functions/<image>.txt (`<entry> <body bytes>`), which
tools/re/ghidra_scripts/ListFunctions.java writes from a Ghidra project of the player's own files. A
function is named when the symbol map names its entry, and described when a note in docs/notes gives
its entry address. Nothing here is matched source yet. --write replaces the README's Progress section.
"""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEGIN, END = "<!-- progress:begin -->\n", "<!-- progress:end -->"
ADDRESS = re.compile(r"(?:0x|FUN_|DAT_)([0-9a-fA-F]{8})\b")
NAMED = re.compile(r"^\w+ = 0x([0-9A-Fa-f]+);", re.MULTILINE)


def functions(stem):
    path = ROOT / "build" / "functions" / (stem + ".txt")
    if not path.is_file():
        sys.exit("%s is missing: run ListFunctions.java on that image first" % path.relative_to(ROOT))
    rows = (line.split() for line in path.read_text().splitlines())
    return {int(entry, 16): int(size) for entry, size in rows}


def share(part, whole):
    count, size = len(part), sum(whole[entry] for entry in part)
    return "%d (%.2f %%), %.2f %% of code" % (count, 100 * count / len(whole), 100 * size / sum(whole.values()))


def report():
    images = tomllib.loads((ROOT / "config" / "images.toml").read_text())["image"]
    notes = [note.read_text() for note in sorted((ROOT / "docs" / "notes").glob("*.md"))]
    cited = {int(address, 16) for note in notes for address in ADDRESS.findall(note)}
    lines = ["| image | functions | matched | named in the symbol map | described by a note |", "|---|---|---|---|---|"]
    whole, all_named, all_described = {}, set(), set()
    for number, image in enumerate(images):
        found = functions(Path(image["symbols"]).stem)
        symbols = ROOT / image["symbols"]
        names = NAMED.findall(symbols.read_text()) if symbols.is_file() else []
        named = {int(address, 16) for address in names} & found.keys()
        # The PhysX DLLs and Bink share one image base: a note's address counts where the map names it.
        described = cited & found.keys() if number == 0 else cited & named
        lines.append(
            "| `%s` | %d | 0 | %s | %s |"
            % (Path(image["file"]).name, len(found), share(named, found), share(described, found))
        )
        whole.update({(number, entry): size for entry, size in found.items()})
        all_named |= {(number, entry) for entry in named}
        all_described |= {(number, entry) for entry in described}
    lines.append("| all | %d | 0 | %s | %s |" % (len(whole), share(all_named, whole), share(all_described, whole)))
    return "\n".join(lines) + "\n"


def main():
    table = report()
    if "--write" in sys.argv[1:]:
        readme = ROOT / "README.md"
        head, rest = readme.read_text().split(BEGIN)
        readme.write_text(head + BEGIN + table + END + rest.split(END, 1)[1])
    print(table, end="")


if __name__ == "__main__":
    main()
