<picture>
  <source media="(prefers-color-scheme: light)" srcset="previews/banner-light.png">
  <img alt="Hamu Icons" src="previews/banner-dark.png">
</picture>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#all-of-them">All icons</a>
</p>

Your file tree is on screen all day. It may as well be nice to look at.

- **Solid shapes.** Filled, not outlined, so they still read at 16 pixels.
- **Two sets of colours.** Pastel on dark, deeper on light. Neither is the other one dimmed.
- **Folders that keep quiet.** One grey folder: filled when closed, hollow when open.
- **Knows today's files.** `CLAUDE.md`, `AGENTS.md`, `.mcp.json`, Biome, Oxc, Rolldown, Drizzle, Gleam, Zig…
- **A crab for Rust.** Obviously.

## In the editor

![The same project in VS Code and Zed, dark and light](previews/editors.png)

## Install

### VS Code

Search the extensions for **Hamu Icons**, then run **Preferences: File Icon Theme** and choose it.

### Zed

Run `zed: extensions`, install **Hamu Icons**, then add to your settings:

```json
"icon_theme": {
  "mode": "system",
  "light": "Hamu Icons Light",
  "dark": "Hamu Icons Dark"
}
```

### Anywhere else

```sh
npm install hamu-icons
```

Plain SVGs in `dark/` and `light/`, and `icons.json`, which says which files get which icon.

## All of them

<picture>
  <source media="(prefers-color-scheme: light)" srcset="previews/icons-light.png">
  <img alt="Every icon with its name" src="previews/icons-dark.png">
</picture>

## Thanks

To [Catppuccin Icons](https://github.com/catppuccin/vscode-icons) (MIT), which these grew out of,
and to [Simple Icons](https://simpleicons.org) (CC0) for the outlines of many logos. The logos
belong to their owners.

[MIT](LICENSE) © nyawave
