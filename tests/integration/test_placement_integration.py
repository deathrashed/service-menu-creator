import importlib.machinery,importlib.util,os,subprocess,tempfile,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'src';l=importlib.machinery.SourceFileLoader('editor',str(root/'Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
HARNESS=os.environ.get('SMC_TEST_HARNESS', '')
@unittest.skipUnless(HARNESS, 'built KDE harness required')
class Placement(unittest.TestCase):
 def test_move_from_top_level_to_actions_category(self):
  with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
   home=Path(d);xdg=home/'.local/share';menus=xdg/'kio/servicemenus';menus.mkdir(parents=True);p=menus/'source.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=inode/directory;\nActions=one;two;\nX-KDE-Submenu=Compress\nX-KDE-Priority=TopLevel\n\n[Desktop Action one]\nName=Moved Action\nExec=/bin/true %F\n\n[Desktop Action two]\nName=Remaining Action\nExec=/bin/true %F\n');p.chmod(0o755);m.move_existing_action(p,0,'Files',home,priority='')
   env=os.environ|{'QT_QPA_PLATFORM':'offscreen','XDG_DATA_HOME':str(xdg)};out=subprocess.check_output([str(HARNESS),str(home)],env=env,text=True)
   lines=out.splitlines();files=next(i for i,line in enumerate(lines) if line.strip().startswith('Files '));moved=next(i for i,line in enumerate(lines) if line.strip().startswith('Moved Action '));compress=next(i for i,line in enumerate(lines) if line.startswith('Compress '));self.assertTrue(files<moved<compress,out)
