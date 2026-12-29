# Hamu Icons

`dark/<icon>.svg` and `light/<icon>.svg`, 16×16. `icons.json` says which files get which icon:

| Pattern | Fits |
|---|---|
| `Cargo.toml` | files with this name |
| `.github/workflows/*.yml` | files directly in this folder |
| `.claude/**/*.md` | files anywhere inside this folder |
| `Dockerfile.*` | names that begin like this; `*` is one part without dots |
| `*.test.ts` | names that end like this |

A name wins over a folder, a folder over a beginning, a beginning over an ending. Among equals
the longest pattern wins. Case doesn't matter. Everything else gets `file`; folders are `folder`
and `folder-open`.

Based on [Catppuccin Icons](https://github.com/catppuccin/vscode-icons) (MIT).
The outlines of many logos are from [Simple Icons](https://simpleicons.org) (CC0 1.0).
Logos belong to their owners.
