"""Move a selected Dolphin service menu and its owned template to Trash."""
import json
import os
import stat
import subprocess
import uuid
from pathlib import Path


class MenuRemovalError(RuntimeError):
    """A trash operation failed; ``backup`` contains the original files."""

    def __init__(self, message, backup):
        super().__init__(message)
        self.backup = backup


def _snapshot(path):
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_CLOEXEC', 0)
    try:
        fd = os.open(path, flags)
    except OSError as error:
        raise ValueError(f'Cannot safely open menu file: {path}: {error}') from error
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError(f'Only regular menu files can be removed: {path}')
        with os.fdopen(fd, 'rb', closefd=False) as source:
            content = source.read()
        after = os.fstat(fd)
    finally:
        os.close(fd)
    signature = lambda info: (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode)
    if signature(before) != signature(after):
        raise ValueError(f'The menu changed while it was being read: {path}')
    return {'path': path, 'content': content, 'mode': stat.S_IMODE(after.st_mode), 'signature': signature(after)}


def _unchanged(snapshot):
    current = _snapshot(snapshot['path'])
    return current['signature'] == snapshot['signature'] and current['content'] == snapshot['content']


def _restore_missing(snapshot):
    """Restore a trashed item only when its original name remains unoccupied."""
    path = snapshot['path']
    if os.path.lexists(path):
        try:
            current = _snapshot(path)
            if current['content'] == snapshot['content'] and current['mode'] == snapshot['mode']:
                return None
        except ValueError:
            pass
        return f'Existing replacement left untouched: {path}'
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
    try:
        fd = os.open(path, flags, snapshot['mode'])
    except FileExistsError:
        return f'Existing replacement left untouched: {path}'
    try:
        with os.fdopen(fd, 'wb') as target:
            target.write(snapshot['content'])
            os.fchmod(target.fileno(), snapshot['mode'])
    except OSError as error:
        return f'Could not restore {path}: {error}'
    return None


def remove_menu(path, expected, home=None, *, expected_template=None):
    """Trash an unchanged .desktop and its owned template; return the backup folder.

    ``expected`` is the installed text read by the editor. For menus installed
    from a Dolphin template, callers must also pass its opened text as
    ``expected_template``. A failed trash operation raises MenuRemovalError;
    the error's ``backup`` attribute points to the preserved snapshots.
    """
    home = Path(home or Path.home()).absolute()
    path = Path(path).absolute()
    data_home = Path(os.environ.get('XDG_DATA_HOME') or home / '.local/share').absolute()
    allowed = data_home / 'kio/servicemenus'
    if path.suffix != '.desktop' or path.parent.resolve() != allowed.resolve():
        raise ValueError('Select a .desktop file in the user service-menu directory.')
    if not isinstance(expected, str):
        raise ValueError('The opened menu snapshot is required.')

    installed = _snapshot(path)
    if installed['content'] != expected.encode('utf-8'):
        raise ValueError('The menu changed since it was opened. Reload it before removing.')
    base = home / 'Scripts/dolphin'
    marker = f'# Installed by {base}/apply-dolphin-menus.sh; edit the template in {base}/menus instead.\n'
    snapshots = [installed]
    if expected.startswith(marker):
        if not isinstance(expected_template, str):
            raise ValueError('The opened source-template snapshot is required.')
        template = _snapshot(base / 'menus' / path.name)
        if template['content'] != expected_template.encode('utf-8'):
            raise ValueError('The source template changed since it was opened. Reload it before removing.')
        snapshots.append(template)

    backup = home / '.local/state/service-menu-creator/backups' / uuid.uuid4().hex
    backup.mkdir(mode=0o700, parents=True, exist_ok=False)
    manifest = []
    for index, snapshot in enumerate(snapshots):
        name = 'installed.desktop' if index == 0 else 'template.desktop'
        target = backup / name
        with target.open('xb') as dest:
            dest.write(snapshot['content'])
        target.chmod(snapshot['mode'])
        manifest.append({'file': name, 'original': str(snapshot['path']), 'mode': snapshot['mode']})
    (backup / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    (backup / 'manifest.json').chmod(0o600)

    attempted = []
    try:
        for snapshot in snapshots:
            if not _unchanged(snapshot):
                raise ValueError(f'The menu changed during removal: {snapshot["path"]}')
        # Move the template first: a partial failure must never leave an active
        # installer-owned template behind while its installed menu is missing.
        for snapshot in reversed(snapshots):
            if not _unchanged(snapshot):
                raise ValueError(f'The menu changed during removal: {snapshot["path"]}')
            attempted.append(snapshot)
            result = subprocess.run(['gio', 'trash', '--', str(snapshot['path'])],
                                    capture_output=True, text=True, timeout=60)
            if result.returncode or os.path.lexists(snapshot['path']):
                raise RuntimeError(result.stderr.strip() or f'Trash did not remove {snapshot["path"]}')
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        problems = []
        for snapshot in reversed(attempted):
            try:
                issue = _restore_missing(snapshot)
                if issue:
                    problems.append(issue)
            except OSError as restore_error:
                problems.append(f'Could not restore {snapshot["path"]}: {restore_error}')
        detail = '; '.join(problems)
        message = f'Could not move the complete menu to Trash: {error}. Backup: {backup}'
        if detail:
            message += f'. {detail}'
        raise MenuRemovalError(message, backup) from error
    return backup
