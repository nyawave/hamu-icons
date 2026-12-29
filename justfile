set windows-shell := ["cmd.exe", "/c"]

default:
    @just --list

# After a change in drawings or icons.toml; needs uv.
build:
    uv run tools/build.py

# The extension of VS Code as a file; needs Node.
vsix: build
    cd packages/vscode && npx --yes @vscode/vsce package --no-dependencies
