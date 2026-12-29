# /// script
# dependencies = ["fonttools==4.69.1", "skia-pathops==0.9.2"]
# ///
import json
import pathlib
import re
import shutil
import tomllib

from drawing import pictures

ROOT = pathlib.Path(__file__).parent.parent
PACKAGES = ROOT / "packages"
THEMES = ("dark", "light")
FOLDER, OPEN_FOLDER = "folder", "folder-open"


def spread(pattern):
    group = re.search(r"\{([^{}]*)\}", pattern)
    if not group:
        return [pattern]
    before, after = pattern[: group.start()], pattern[group.end() :]
    return [done for part in group[1].split(",") for done in spread(before + part + after)]


def load(path):
    source = tomllib.loads(path.read_text(encoding="utf8"))

    def patterns(written):
        for pattern in written:
            inside = re.sub(r"\{([^{}]*)<(\w+)>", lambda m: "{" + m[1] + source["sets"][m[2]], pattern)
            whole = re.sub(r"<(\w+)>", lambda m: "{" + source["sets"][m[1]] + "}", inside)
            yield from spread(whole)

    icons = {icon: list(patterns(written)) for icon, written in source["icons"].items()}
    owners = {}
    for icon, written in icons.items():
        for pattern in written:
            other = owners.setdefault(pattern.lower(), icon)
            if other != icon or written.count(pattern) > 1:
                raise ValueError(f"{pattern} is in {other} and in {icon}")
    for language, icon in source["languages"].items():
        if icon not in icons:
            raise ValueError(f"{language} has no icon {icon}")
    return icons, source["languages"]


def kind(pattern):
    if "/" in pattern:
        return "place"
    if pattern.startswith("*."):
        return "extension"
    return "beginning" if "*" in pattern else "name"


def of_kind(icons, wanted):
    for icon, patterns in icons.items():
        for pattern in patterns:
            if kind(pattern) == wanted:
                yield pattern, icon


def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, str):
        content = json.dumps(content, indent=2) + "\n"
    path.write_text(content, encoding="utf8", newline="\n")


def vscode(icons, languages):
    names = {pattern.lower(): icon for pattern, icon in of_kind(icons, "name")}
    extensions = {pattern[2:].lower(): icon for pattern, icon in of_kind(icons, "extension")}
    for pattern, icon in of_kind(icons, "place"):
        # VS Code compares only the folder a file is directly in.
        *folders, last = [part for part in pattern.lower().split("/") if part != "**"]
        if last.startswith("*."):
            extensions[f"{folders[-1]}/{last[2:]}"] = icon
        elif folders:
            names[f"{folders[-1]}/{last}"] = icon

    def side(end):
        ended = lambda table: {key: icon + end for key, icon in sorted(table.items())}
        return {
            "file": "file" + end,
            "folder": FOLDER + end,
            "folderExpanded": OPEN_FOLDER + end,
            "fileNames": ended(names),
            "fileExtensions": ended(extensions),
            "languageIds": ended(languages),
        }

    pictures = {
        icon + end: {"iconPath": f"./icons/{theme}/{icon}.svg"}
        for theme, end in (("dark", ""), ("light", "-light"))
        for icon in sorted([*icons, FOLDER, OPEN_FOLDER])
    }
    return {"iconDefinitions": pictures, "hidesExplorerArrows": True, **side(""), "light": side("-light")}


def spellings(name):
    # Zed tells README.md from readme.md.
    stem, dot, rest = name.partition(".")
    yield name
    yield name.lower()
    if stem and stem[0].isupper():
        yield stem.upper() + dot + rest
        yield stem.capitalize() + dot + rest


def zed(icons):
    stems, suffixes = {}, {}
    for pattern, icon in of_kind(icons, "name"):
        stems |= dict.fromkeys(spellings(pattern), icon)
    for pattern, icon in of_kind(icons, "extension"):
        extension = pattern[2:]
        suffixes[extension] = icon
        if "." not in extension:
            suffixes[extension.upper()] = icon

    def theme(name):
        paths = {icon: {"path": f"./icons/{name}/{icon}.svg"} for icon in sorted(icons)}
        paths["default"] = paths["file"]
        return {
            "name": f"Hamu Icons {name.capitalize()}",
            "appearance": name,
            "directory_icons": {
                "collapsed": f"./icons/{name}/{FOLDER}.svg",
                "expanded": f"./icons/{name}/{OPEN_FOLDER}.svg",
            },
            "file_stems": dict(sorted(stems.items())),
            "file_suffixes": dict(sorted(suffixes.items())),
            "file_icons": paths,
        }

    return {
        "$schema": "https://zed.dev/schema/icon_themes/v0.3.0.json",
        "name": "Hamu Icons",
        "author": "nyawave",
        "themes": [theme(name) for name in THEMES],
    }


def main():
    icons, languages = load(ROOT / "icons.toml")
    drawings = {source.stem: source for source in sorted((ROOT / "drawings").glob("*.svg"))}
    apart = drawings.keys() ^ {*icons, FOLDER, OPEN_FOLDER}
    if apart:
        raise SystemExit(f"only drawn or only named: {sorted(apart)}")

    folders = [PACKAGES / "svg", PACKAGES / "vscode/icons", PACKAGES / "zed/icons"]
    for folder in folders:
        for theme in THEMES:
            shutil.rmtree(folder / theme, ignore_errors=True)
    for name, source in drawings.items():
        for theme, picture in pictures(source).items():
            for folder in folders:
                save(folder / theme / f"{name}.svg", picture)

    save(PACKAGES / "svg/icons.json", icons)
    save(PACKAGES / "vscode/theme.json", vscode(icons, languages))
    save(PACKAGES / "zed/icon_themes/hamu-icons.json", zed(icons))
    for package in ("svg", "vscode", "zed"):
        shutil.copyfile(ROOT / "LICENSE", PACKAGES / package / "LICENSE")
    print(f"{len(drawings)} icons")


if __name__ == "__main__":
    main()
