#!/usr/bin/env python3
"""Run tests with a private home and freshly built KDE integration fixtures."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / 'tests'


def run(command, env, *, timeout=90):
    print('+', ' '.join(map(str, command)), flush=True)
    subprocess.run(list(map(str, command)), cwd=ROOT, env=env, check=True, timeout=timeout)


def isolated(base):
    home = Path(base)
    env = os.environ.copy()
    env.update(HOME=str(home), XDG_DATA_HOME=str(home / 'data'),
               XDG_CONFIG_HOME=str(home / 'config'), XDG_CACHE_HOME=str(home / 'cache'),
               XDG_STATE_HOME=str(home / 'state'), QT_QPA_PLATFORM='offscreen',
               PYTHONDONTWRITEBYTECODE='1')
    env.pop('QT_PLUGIN_PATH', None)
    return env


def main():
    with tempfile.TemporaryDirectory(prefix='smc-tests-') as tmp:
        base = Path(tmp)
        env = isolated(base / 'home')
        Path(env['HOME']).mkdir()
        run([sys.executable, '-m', 'unittest', 'discover', '-s', TESTS / 'unit', '-v'], env)
        if (TESTS / 'test_install.py').exists():
            run([sys.executable, '-m', 'unittest', 'discover', '-s', TESTS, '-p', 'test_install.py', '-v'], env)
        for script in sorted((TESTS / 'ui').glob('test_*.py')):
            if script.name == 'test_icon_ui.py' and os.environ.get('SMC_TEST_NETWORK') != '1':
                print('Skipping live Iconify test (set SMC_TEST_NETWORK=1 to enable)', flush=True)
                continue
            with tempfile.TemporaryDirectory(prefix='ui-', dir=base) as ui_home:
                run([sys.executable, script], isolated(ui_home), timeout=45)
        plugin_build, harness_build = base / 'plugin-build', base / 'harness-build'
        run(['cmake', '-S', ROOT / 'plugin', '-B', plugin_build], env)
        run(['cmake', '--build', plugin_build, '--parallel'], env)
        run(['cmake', '-S', TESTS / 'harness', '-B', harness_build], env)
        run(['cmake', '--build', harness_build, '--parallel'], env)
        plugins = base / 'plugins'
        destination = plugins / 'kf6/kfileitemaction'
        destination.mkdir(parents=True)
        candidates = list(plugin_build.glob('*service-menu-creator-plugin*.so'))
        if len(candidates) != 1:
            raise RuntimeError(f'Expected one built plugin, found {candidates}')
        shutil.copy2(candidates[0], destination / 'service-menu-creator-plugin.so')
        env.update(SMC_TEST_PLUGIN_PATH=str(plugins), SMC_TEST_HARNESS=str(harness_build / 'menuinspect'))
        run([sys.executable, '-m', 'unittest', 'discover', '-s', TESTS / 'integration', '-v'], env)


if __name__ == '__main__':
    main()
