#!/usr/bin/env python3
"""Install the editor locally; opt in separately to Dolphin integration."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SYSTEM_DOLPHIN_DESKTOP = Path('/usr/share/applications/org.kde.dolphin.desktop')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(path):
    if path.is_symlink():
        return {'kind': 'symlink', 'target': os.readlink(path)}
    if path.is_file():
        return {'kind': 'file', 'sha256': digest(path.read_bytes())}
    if path.exists():
        return {'kind': 'other'}
    return None


def desktop_arg(path):
    s = str(path).replace('%', '%%')
    if any(c in s for c in ' \t\n"\\$`'):
        s = '"' + ''.join('\\' + c if c in '\\"$`' else c for c in s) + '"'
    return s


def build_plugin():
    with tempfile.TemporaryDirectory(prefix='service-menu-build-') as tmp:
        subprocess.run(['cmake', '-S', str(ROOT / 'plugin'), '-B', tmp], check=True)
        subprocess.run(['cmake', '--build', tmp], check=True)
        result = (Path(tmp) / 'libservice-menu-creator-plugin.so').read_bytes()
        if not result:
            raise RuntimeError('Built plugin is empty')
        return result


def make_plan(home, data, nested, plugin_data=None):
    dev = home / 'Scripts/Development'
    app = dev / 'Service-Menu-Creator'
    wrapper = dev / 'Launch-Dolphin-With-Menus'
    # Each entry is (file contents, executable); symlinks carry a Path instead.
    plan = {app: ((ROOT / 'src/Service-Menu-Creator').read_bytes(), True)}
    for name in ('quickview_theme.py', 'menu_removal.py', 'chevron-down.svg'):
        plan[dev / 'Service-Menu-Creator-Resources' / name] = ((ROOT / 'src/Service-Menu-Creator-Resources' / name).read_bytes(), False)
    launcher = ('[Desktop Entry]\nType=Application\nName=Service Menu Creator\n'
                'Comment=Create Dolphin actions with simple settings\nExec=' + desktop_arg(app) +
                '\nIcon=preferences-system\nTerminal=false\nCategories=Qt;KDE;Utility;\n')
    plan[data / 'applications/service-menu-creator.desktop'] = (launcher.encode(), False)
    if nested:
        for name in ('CMakeLists.txt', 'plugin.cpp', 'plugin.json'):
            plan[dev / 'Service-Menu-Creator-Plugin' / name] = ((ROOT / 'plugin' / name).read_bytes(), False)
        plan[data / 'service-menu-creator/qt-plugins/kf6/kfileitemaction/service-menu-creator-plugin.so'] = (plugin_data, False)
        script = ('#!/usr/bin/env bash\nset -euo pipefail\n'
                  'plugin_root="${XDG_DATA_HOME:-$HOME/.local/share}/service-menu-creator/qt-plugins"\n'
                  'export QT_PLUGIN_PATH="$plugin_root${QT_PLUGIN_PATH:+:$QT_PLUGIN_PATH}"\n'
                  'exec /usr/bin/dolphin "$@"\n')
        plan[wrapper] = (script.encode(), True)
        plan[home / '.local/bin/dolphin'] = (wrapper, True)
        source = SYSTEM_DOLPHIN_DESKTOP.read_text()
        if '\nExec=dolphin %u\n' not in source:
            raise RuntimeError('System Dolphin launcher has an unexpected Exec line')
        source = '# User launcher for Service Menu Creator nested actions.\n' + source.replace('\nExec=dolphin %u\n', '\nExec=' + desktop_arg(wrapper) + ' %u\n', 1)
        plan[data / 'applications/org.kde.dolphin.desktop'] = (source.encode(), False)
    return plan


def desired_fingerprint(value):
    contents, _ = value
    if isinstance(contents, Path):
        return {'kind': 'symlink', 'target': str(contents)}
    if contents is None:
        return None
    return {'kind': 'file', 'sha256': digest(contents)}


def read_manifest(path):
    if not path.exists() and not path.is_symlink():
        return {}
    if path.is_symlink() or not path.is_file():
        raise RuntimeError('Installer manifest is not a regular file')
    try:
        data = json.loads(path.read_text())
        if data.get('format') != 1 or not isinstance(data.get('files'), dict):
            raise ValueError
        return data['files']
    except (ValueError, TypeError, AttributeError):
        raise RuntimeError('Installer manifest is invalid; refusing to overwrite it') from None


def check_plan(plan, owned, deferred=False):
    conflicts = []
    snapshots = {}
    for path, value in plan.items():
        current = fingerprint(path)
        snapshots[path] = current
        want = desired_fingerprint(value)
        if current is not None and current != want and current != owned.get(str(path)):
            # The binary cannot be compared with the source until it is built.
            if not (deferred and want is None and current.get('kind') == 'file'):
                conflicts.append(path)
        for parent in path.parents:
            if parent.exists() and not parent.is_dir():
                conflicts.append(parent)
                break
    if conflicts:
        raise RuntimeError('Refusing to replace unowned or modified paths:\n' + '\n'.join(str(p) for p in dict.fromkeys(conflicts)))
    return snapshots


def write_target(path, value):
    contents, executable = value
    path.parent.mkdir(parents=True, exist_ok=True)
    # A temporary sibling permits atomic replacement on the target filesystem.
    fd, temporary = tempfile.mkstemp(prefix='.service-menu-', dir=path.parent)
    try:
        if isinstance(contents, Path):
            os.close(fd)
            os.unlink(temporary)
            os.symlink(str(contents), temporary)
        else:
            with os.fdopen(fd, 'wb') as output:
                output.write(contents)
            os.chmod(temporary, 0o755 if executable else 0o644)
        os.replace(temporary, path)
    finally:
        if os.path.lexists(temporary):
            os.unlink(temporary)


def install(plan, owned, manifest, snapshots):
    state = manifest.parent
    state.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=time.strftime('backup-%Y%m%d-%H%M%S-'), dir=state))
    written = []
    backups = {}
    try:
        # Check all paths again before touching any of them.
        for path, old in snapshots.items():
            if fingerprint(path) != old:
                raise RuntimeError('Path changed during preflight: ' + str(path))
        for index, (path, value) in enumerate(plan.items()):
            if fingerprint(path) == desired_fingerprint(value):
                continue
            if snapshots[path] is not None:
                saved = backup / str(index)
                if path.is_symlink():
                    os.symlink(os.readlink(path), saved)
                else:
                    shutil.copy2(path, saved)
                backups[str(path)] = str(saved)
            write_target(path, value)
            written.append(path)
        (backup / 'paths.json').write_text(json.dumps(backups, indent=2) + '\n')
        records = dict(owned)
        records.update({str(path): desired_fingerprint(value) for path, value in plan.items()})
        write_target(manifest, ((json.dumps({'format': 1, 'files': records}, indent=2) + '\n').encode(), False))
        print('Installed. Backups:', backup)
    except Exception:
        for path in reversed(written):
            if fingerprint(path) != desired_fingerprint(plan[path]):
                continue
            saved = backups.get(str(path))
            if saved:
                os.replace(saved, path)
            else:
                path.unlink(missing_ok=True)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='make the previewed changes')
    parser.add_argument('--nested', action='store_true', help='also build and install nested Dolphin menu integration')
    args = parser.parse_args(argv)
    home = Path(os.environ['HOME']).expanduser().absolute()
    data = Path(os.environ.get('XDG_DATA_HOME') or home / '.local/share').expanduser().absolute()
    state = Path(os.environ.get('XDG_STATE_HOME') or home / '.local/state').expanduser().absolute()
    manifest = state / 'service-menu-creator/install-manifest.json'
    try:
        owned = read_manifest(manifest)
        plan = make_plan(home, data, args.nested)
        check_plan(plan, owned, deferred=args.nested)
        print('Planned installation:')
        for path in plan:
            print(' ', path)
        if not args.apply:
            print('Preview only. Use --apply to install; add --nested for Dolphin integration.')
            if args.nested:
                print('Existing plugin ownership will be checked after building.')
            return 0
        if args.nested:
            binary = build_plugin()
            plan = make_plan(home, data, True, binary)
        snapshots = check_plan(plan, owned)
        install(plan, owned, manifest, snapshots)
        return 0
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print('Installation stopped:', error, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
