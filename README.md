# Service Menu Creator

Create and edit Dolphin right-click actions with a visual editor. Organize actions into categories, preview their names and icons, and configure commands and selection rules without hand-editing desktop files.

![The Service Menu Creator editor](docs/editor.png)

## Run from this checkout

On Fedora KDE, install PyQt6 and the KDE/Qt development tools needed by the optional nested-menu plugin:

```sh
sudo dnf install python3-pyqt6 kf6-kio-devel kf6-kcoreaddons-devel kf6-kconfig-devel kf6-kservice-devel cmake gcc-c++
python3 src/Service-Menu-Creator
```

The editor can manage standard Dolphin service menus on its own. Nested categories require the companion Qt/KDE plugin and a Dolphin process launched with its plugin search path. See the [user guide](docs/guide.md) for the menu options, installation effects and limitations.

## Install for your user

Preview the files to be installed, then apply the changes:

```sh
python3 scripts/install.py
python3 scripts/install.py --apply
```

To also build and install the nested-menu plugin and configure the user Dolphin launcher, add `--nested` to both commands:

```sh
python3 scripts/install.py --nested
python3 scripts/install.py --apply --nested
```

The installer uses `~/Scripts/Development` for the editor and honors `XDG_DATA_HOME` and `XDG_STATE_HOME` for desktop integration and installer state. It refuses to replace files that differ from its recorded installation, and backs up owned files before updating them. Existing byte-identical files can be adopted. Close and reopen Dolphin after installing the plugin. Changes to the checkout take effect in the installed app after running the installer again.

## Tests

```sh
make test
```

The offline suite includes isolated UI and KDE plugin checks. `make test-online` also checks the Iconify integration and requires network access. The plugin tests require the development packages listed above.

## What it does

- Shows formatted and source previews as you edit; searches actions by name.
- Creates actions, separators and nested categories; supports copying, ordering and moving actions.
- Configures programs, Python/Bash/sh/Node.js runners, terminal use, file types and selection counts.
- Selects installed icons or searches Iconify when requested.
- Confirms changes to existing menus, detects outside edits, and keeps backups. Menu removal moves the descriptor and its owned template to Trash without deleting its scripts.

## Project layout

- `src/` — editor and its adjacent resources.
- `plugin/` — C++ KDE file-action plugin for nested menus.
- `scripts/` — local installation tools.
- `tests/` — isolated behavior, UI and plugin checks.

The QuickView-inspired QuickLook theme is currently fixed; it does not automatically follow later QuickView theme changes. Nested actions are grouped under **Actions → Custom Actions**. Standard and nested menus use different backends, so copying and checking an action is required when moving it between them.

No license has been selected for this repository yet.
