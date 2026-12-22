# Service Menu Creator

Open **Service Menu Creator** from the application launcher. Search the sidebar and select an action to edit its menu. The Formatted and Source controls switch between the menu tree and desktop-file text. Both previews update before saving. The interface uses QuickView’s QuickLook dark palette; it does not automatically track later QuickView theme changes.

Use **Add**, **Duplicate**, **Copy**, **Paste**, **Separator** and **Remove** to edit actions. Drag an action within its menu to reorder it. A standard menu action can be dragged into another standard category; if its file contains several actions, the creator confirms the move, keeps the source selection rules and creates a separate service-menu file. Copying from a complex existing action into a creator-managed menu may omit unsupported action-specific settings; the creator asks before doing so.

Choose **Nested Custom Actions** in Menu Settings to place actions under **Actions → Custom Actions → Category**. Set an action's Subcategory to a path such as `Convert/Formats` for further levels. Drag actions between categories and subcategories within the same nested menu. To move a standard action into a nested menu, copy and paste it, check its behavior, then remove the original; direct dragging between these two backends is not supported. Menu Order controls the order of nested menu files; action order and separators are controlled by the action list. KDE sorts standard actions from separate desktop files together, so their combined order cannot be controlled across files by this editor.

For program execution, select an executable or choose a Python, Bash, sh or Node.js runner. Arguments are separate from the program; the Pass Selection setting adds selected paths. Terminal mode opens the action in Konsole. Existing complex commands are preserved in the advanced command mode. Menu Settings also provide file types, protocol restrictions, placement and selection-count limits (including a comma-separated list of exact counts); **Requires Program** applies to nested actions.

Use **Choose…** beside an icon to browse installed icons or search Iconify. Iconify is contacted only when you search; selected SVGs are saved under `~/.local/share/icons/service-menu-creator`.

Saving changes to an existing menu asks for confirmation and keeps a backup under `~/.local/state/service-menu-creator/backups`. Existing files and their Dolphin templates are checked for outside changes before saving. Source and installed templates retain unrelated settings separately. The creator cannot safely edit a menu whose template and installed action lists differ until those differences are resolved. Closing with unsaved edits asks whether to discard them. If an edited name has translations, those translations are kept and the confirmation warns that another locale may still display them. **Remove Menu…** asks for confirmation, keeps a backup and moves the menu and its owned template to Trash; it does not remove their programs or scripts.

Nested actions require the accompanying Fedora plugin. Dolphin's user launcher and `~/.local/bin/dolphin` start it with the plugin search path; close all Dolphin windows and reopen Dolphin after installing or updating the plugin. Programs that bypass the launcher and execute `/usr/bin/dolphin` directly do not automatically get that search path. Standard service menus continue to work without the plugin.

To rebuild the plugin after a KDE or Qt update, from the repository root run:

```sh
cmake -S plugin -B build/plugin
cmake --build build/plugin
```

Use the project installer to install the rebuilt plugin. Close and reopen Dolphin after installing it. Building requires the Fedora KDE/Qt development libraries, CMake and a C++ compiler.
