import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = os.environ.get('SMC_TEST_HARNESS', '')

@unittest.skipUnless(os.environ.get('SMC_TEST_HARNESS') and os.environ.get('SMC_TEST_PLUGIN_PATH'), 'built KDE harness and plugin required')
class CategoryLabels(unittest.TestCase):
 def test_ampersand_remains_literal_in_category(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); xdg=root/'data'; menus=xdg/'kio/servicemenus'; menus.mkdir(parents=True)
   menu=menus/'example.desktop';menu.write_text('''[Desktop Entry]
Type=Service
MimeType=inode/directory;
Actions=
X-SMC-NestedMenu=true
X-SMC-Actions=item;
X-KDE-Submenu=R&D
Icon=folder
NoDisplay=true
Hidden=true

[Desktop Action item]
Name=Build & Run
Exec=/usr/bin/true %F
X-SMC-Submenu=Inputs & Outputs
''');menu.chmod(0o755)
   env=os.environ|{'QT_QPA_PLATFORM':'offscreen','QT_PLUGIN_PATH':os.environ['SMC_TEST_PLUGIN_PATH'],'XDG_DATA_HOME':str(xdg)}
   output=subprocess.check_output([str(HARNESS),str(root)],env=env,text=True)
   self.assertIn('R&&D',output)
   self.assertIn('Inputs && Outputs',output)
   self.assertIn('Build && Run',output)

if __name__=='__main__':unittest.main()
