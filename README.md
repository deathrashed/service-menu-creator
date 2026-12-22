<div align="center">

<p align="center"><img src="docs/images/hero.svg" width="100%" alt="Service Menu Creator: a visual editor for Dolphin actions."></p>

<p align="center"><strong>Create, organise and edit Dolphin right-click actions with a visual editor.</strong></p>

<p align="center"><a href="#requirements"><img src="docs/images/badge-linux.svg" height="28" alt="Linux"></a> <a href="#first-menu"><img src="docs/images/badge-dolphin.svg" height="28" alt="Dolphin"></a> <a href="#nested-menus"><img src="docs/images/badge-plasma.svg" height="28" alt="KDE Plasma 6"></a> <a href="#run-from-source"><img src="docs/images/badge-python.svg" height="28" alt="Python and Qt"></a></p>

<p align="center"><a href="#quick-start"><b>Quick Start</b></a> · <a href="#first-menu">First Menu</a> · <a href="#nested-menus">Nested Menus</a> · <a href="#settings">Settings</a> · <a href="#help">Help</a> · <a href="#development">Development</a></p>

</div>

Turn a program or script into a right-click action, choose when it appears, and arrange it alongside your other menus. See names, icons and separators in the sidebar as you edit, or switch to the generated source when you need the details.

<p align="center"><img src="docs/editor.png" width="100%" alt="The Service Menu Creator editor showing a formatted action list beside fields for the action name, program, selection, category and icons."></p>

<a name="quick-start"></a>

## <img src="docs/images/download.svg" height="24" align="absmiddle" alt=""> Quick Start

From this project directory on Fedora KDE, install the editor's Python dependency and run it:

```sh
sudo dnf install python3-pyqt6
python3 src/Service-Menu-Creator
```

To add an application launcher for your user, preview the installation first, then apply it:

```sh
python3 scripts/install.py
python3 scripts/install.py --apply
```

Search for **Service Menu Creator** in your application launcher. The editor is installed in `~/Scripts/Development`; your checkout stays separate. To apply later source changes to the installed app, run the installer again.

<a name="requirements"></a>

### Requirements

| Feature | What You Need |
| --- | --- |
| Editor and standard actions | Linux, KDE Dolphin, Python 3 and PyQt6. The commands above are for Fedora. |
| Nested custom menus | KDE Frameworks 6 and Qt 6 development packages, CMake and a C++ compiler to build the included plugin. See [Nested Menus](#nested-menus). |
| Terminal actions | Konsole. |
| Iconify search | An internet connection. Local icon selection works without it. |
| An action's command | The program or interpreter used by that action must be installed separately. |

> [!NOTE]
> The nested plugin and installer target Fedora's KDE 6 layout; other distributions may need different package names or integration paths.

<a name="first-menu"></a>

## <img src="docs/images/rocket.svg" height="24" align="absmiddle" alt=""> First Menu

Create a standard action for a program you already have installed:

1. Click **New Menu**. In **Actions**, enter an **Action Name**, choose **Run As** and select the **Program**. Add arguments if the program needs them.
2. Choose **Pass Selection**: send all selected items together, run once per item, or pass no selection. Turn on **Terminal** if you want output in Konsole.
3. Open **Menu Settings**. Pick a **Category**, choose whether the action appears for files or folders, and set selection limits if needed.
4. Choose an **Action Icon** if you want one. Review the sidebar in **Formatted** view or inspect **Source**, then click **Save Menu**.
5. In Dolphin, right-click a matching item and look under **Actions** and the category you chose. Availability also depends on the selection and the menu's settings.

Existing menus appear in the sidebar. Select one to edit it, or use **Open Menu File** to open a descriptor. Changes remain in the editor until you save; edits to existing menus require confirmation.

<a name="organise"></a>

## <img src="docs/images/menu.svg" height="24" align="absmiddle" alt=""> Organise Actions

| To Do This | Use |
| --- | --- |
| Add or reuse an action | **Add**, **Duplicate**, **Copy** and **Paste** in the Actions tab. |
| Group related actions | **Separator**, **Move Up** and **Move Down**, or drag actions within a menu. |
| Move an action | Drag it between supported categories. The editor confirms moves that affect existing files. |
| Inspect the result | Switch between **Formatted** and **Source** in the sidebar. Search filters the menu list. |
| Edit a command directly | Use **Existing Command (Advanced)** under **Pass Selection** for an existing complex command. |
| Remove a menu | **Remove Menu…** confirms the operation, backs up its descriptor and moves it and its owned template to Trash. Programs and scripts are not removed. |

For standard menus, KDE combines and sorts actions from separate desktop files; this editor cannot control their combined order. Copying complex existing actions into a creator-managed menu can omit unsupported action-specific settings. Review the warning and test the resulting action.

<a name="nested-menus"></a>

## <img src="docs/images/layers.svg" height="24" align="absmiddle" alt=""> Nested Menus

The included plugin adds **Actions → Custom Actions → Category** in Dolphin. It supports further levels, separators and menu ordering for actions created with the nested backend.

On Fedora KDE, install the build dependencies and preview the integration:

```sh
sudo dnf install python3-pyqt6 kf6-kio-devel kf6-kcoreaddons-devel kf6-kconfig-devel kf6-kservice-devel cmake gcc-c++
python3 scripts/install.py --nested
```

If the listed paths are appropriate, build and install the plugin and launcher integration:

```sh
python3 scripts/install.py --apply --nested
```

Close all Dolphin windows and reopen Dolphin through its application launcher or the installed `dolphin` wrapper. A process launched directly as `/usr/bin/dolphin` bypasses that wrapper and may not load the plugin.

In **Menu Settings**, enable **Use nested Custom Actions menu** and choose a **Category**. An action's **Subcategory** can be a path such as `Convert/Formats`. **Menu Order** controls the order of nested menu files; action order and separators are set in the Actions list. Set a category or subcategory icon where useful.

Standard and nested actions use different backends. To move between them, copy and paste the action, check its behavior, then remove the original. The [user guide](docs/guide.md) explains the supported moves and editing limits.

<a name="settings"></a>

## <img src="docs/images/sliders.svg" height="24" align="absmiddle" alt=""> Settings and Icons

| Setting | What It Controls |
| --- | --- |
| **Run As** | Execute a program directly or run a script with Python, Bash, sh or Node.js. |
| **Arguments** and **Pass Selection** | Arguments to the program and how selected paths are passed. |
| **Show For** and **MIME Types** | Files, folders or a custom semicolon-separated list of MIME types. |
| **Selection Count** | Minimum, maximum or exact counts; exact counts can be a comma-separated list. |
| **Protocols** | The protocols for which the action is available. |
| **Placement** | Actions menu, top level or important placement. |
| **Requires Program** | An executable required for a nested action to appear. |
| **Category Icon** and **Action Icon** | Installed icon names or icon files; nested actions also support a subcategory icon. |

Click **Choose…** to browse installed icons or search Iconify. Iconify receives your search text only when you search online. Selected SVGs are saved under `~/.local/share/icons/service-menu-creator`.

<a name="safety"></a>

## <img src="docs/images/shield.svg" height="24" align="absmiddle" alt=""> Changes and Backups

Saving an existing menu asks for confirmation and keeps a backup in `~/.local/state/service-menu-creator/backups`. The editor checks for outside changes before saving. If the installed action list and its owned template differ, resolve the difference before editing that menu. Unsaved edits also prompt when you close the window.

The installer previews by default. It adopts existing files only when they match, refuses to replace unowned or modified files, and backs up owned files before updating them. Its state and backups are stored under `$XDG_STATE_HOME/service-menu-creator` (normally `~/.local/state/service-menu-creator`). For nested integration it also installs a user Dolphin launcher and wrapper. It does not need `sudo` to install the app.

<a name="help"></a>

## <img src="docs/images/help.svg" height="24" align="absmiddle" alt=""> Help

| Problem | What To Try |
| --- | --- |
| An action is missing | Check **Show For**, MIME types, selection count and placement. Right-click a matching file or folder. |
| Nested actions do not appear | Install with `--apply --nested`, close all Dolphin windows and reopen it through the launcher or wrapper. |
| A command does not run | Check the program path, interpreter, arguments and whether it expects one path or multiple paths. Use **Terminal** to inspect output. |
| An icon is missing | Choose an installed icon or file and check the preview. Online Iconify searches need a connection. |
| Saving reports an outside change | Reload and review the current menu and template before trying again. |
| The installer refuses a path | The file is modified or unowned. Review it and the preview before deciding how to handle it; the installer will not overwrite it. |

See the [user guide](docs/guide.md) for editing behavior, backups and plugin details.

<a name="development"></a>
<a name="run-from-source"></a>

## <img src="docs/images/code.svg" height="24" align="absmiddle" alt=""> Run From Source

Run the editor directly with `python3 src/Service-Menu-Creator`. The UI uses a fixed QuickView-inspired QuickLook palette; it does not automatically follow changes to QuickView's theme.

Run the offline tests from the project directory:

```sh
make test
```

The suite runs unit tests, offscreen UI checks and KDE plugin integration tests in temporary environments. It builds the plugin, so it needs the development packages listed above. `make test-online` also runs the Iconify test and requires network access.

<details>
<summary><img src="docs/images/terminal.svg" height="14" align="absmiddle" alt=""> <b>Repository Structure</b></summary>

```text
service-menu-creator/
├── src/       # Editor and adjacent resources
├── plugin/    # KDE file-action plugin for nested menus
├── scripts/   # Per-user installer
├── tests/     # Unit, UI and KDE integration checks
└── docs/      # User guide and README artwork
```

</details>

No license has been selected for this repository yet.
