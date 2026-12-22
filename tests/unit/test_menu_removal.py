import importlib.util, os, stat, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
MODULE=Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator-Resources/menu_removal.py'
spec=importlib.util.spec_from_file_location('menu_removal', MODULE); removal=importlib.util.module_from_spec(spec);spec.loader.exec_module(removal)

class RemovalTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(dir=Path(__file__).parent);self.home=Path(self.tmp.name);self.data=self.home/'.local/share';self.menus=self.data/'kio/servicemenus';self.menus.mkdir(parents=True)
  self.env=patch.dict(os.environ,{'HOME':str(self.home),'XDG_DATA_HOME':str(self.data)});self.env.start()
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def make_owned(self):
  base=self.home/'Scripts/dolphin';template=base/'menus/test.desktop';template.parent.mkdir(parents=True);template.write_text('[Desktop Entry]\nActions=test;\n');template.chmod(0o640)
  marker=f'# Installed by {base}/apply-dolphin-menus.sh; edit the template in {base}/menus instead.\n';installed=self.menus/'test.desktop';installed.write_text(marker+template.read_text());installed.chmod(0o755)
  return installed,template
 def test_unowned_menu_moves_to_isolated_trash_and_retains_backup(self):
  p=self.menus/'file.desktop';p.write_text('[Desktop Entry]\nActions=x;\n');p.chmod(0o751);other=self.home/'script.sh';other.write_text('untouched');backup=removal.remove_menu(p,p.read_text(),self.home)
  self.assertFalse(p.exists());self.assertEqual(other.read_text(),'untouched');self.assertEqual((backup/'installed.desktop').read_text(),'[Desktop Entry]\nActions=x;\n');self.assertEqual(stat.S_IMODE((backup/'installed.desktop').stat().st_mode),0o751);self.assertTrue(any((self.data/'Trash/files').iterdir()))
 def test_owned_menu_and_template_move_to_trash_with_both_backups(self):
  p,t=self.make_owned();orig=p.read_text();template=t.read_text();backup=removal.remove_menu(p,orig,self.home,expected_template=template)
  self.assertFalse(p.exists());self.assertFalse(t.exists());self.assertEqual((backup/'installed.desktop').read_text(),orig);self.assertEqual((backup/'template.desktop').read_text(),template);self.assertEqual(stat.S_IMODE((backup/'template.desktop').stat().st_mode),0o640)
 def test_stale_or_missing_template_snapshot_is_refused(self):
  p,t=self.make_owned();orig=p.read_text();before=t.read_text();t.write_text(before+'# changed\n')
  with self.assertRaises(ValueError):removal.remove_menu(p,orig,self.home,expected_template=before)
  with self.assertRaises(ValueError):removal.remove_menu(p,orig,self.home)
  self.assertEqual(p.read_text(),orig);self.assertEqual(t.read_text(),before+'# changed\n')
 def test_stale_installed_and_unrelated_paths_are_refused(self):
  p=self.menus/'menu.desktop';p.write_text('changed')
  with self.assertRaises(ValueError):removal.remove_menu(p,'old',self.home)
  script=self.home/'script.sh';script.write_text('keep')
  with self.assertRaises(ValueError):removal.remove_menu(script,'keep',self.home)
  self.assertEqual(script.read_text(),'keep');self.assertEqual(p.read_text(),'changed')
 def test_partial_failure_restores_files_and_preserves_modes(self):
  p,t=self.make_owned();orig=p.read_text();before=t.read_text();calls=[]
  def trash(cmd,**kwargs):
   target=Path(cmd[-1]);calls.append(target)
   if len(calls)==1:target.unlink();return subprocess.CompletedProcess(cmd,0,'','')
   return subprocess.CompletedProcess(cmd,1,'','failed')
  with patch.object(removal.subprocess,'run',side_effect=trash):
   with self.assertRaises(removal.MenuRemovalError):removal.remove_menu(p,orig,self.home,expected_template=before)
  self.assertEqual(p.read_text(),orig);self.assertEqual(t.read_text(),before);self.assertEqual(stat.S_IMODE(t.stat().st_mode),0o640)
 def test_partial_failure_does_not_overwrite_a_concurrent_replacement(self):
  p,t=self.make_owned();orig=p.read_text();before=t.read_text();calls=[]
  def trash(cmd,**kwargs):
   target=Path(cmd[-1]);calls.append(target)
   if len(calls)==1:target.unlink();return subprocess.CompletedProcess(cmd,0,'','')
   calls[0].write_text('replacement');return subprocess.CompletedProcess(cmd,1,'','failed')
  with patch.object(removal.subprocess,'run',side_effect=trash):
   with self.assertRaises(removal.MenuRemovalError) as raised:removal.remove_menu(p,orig,self.home,expected_template=before)
  self.assertEqual(calls[0].read_text(),'replacement');self.assertIn('replacement',str(raised.exception));self.assertTrue(raised.exception.backup.exists())

class SymlinkSafety(unittest.TestCase):
 def test_symlink_descriptor_is_never_followed_or_trashed(self):
  with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
   home=Path(d);data=home/'.local/share';menus=data/'kio/servicemenus';menus.mkdir(parents=True);target=home/'target.desktop';target.write_text('keep');link=menus/'link.desktop';link.symlink_to(target)
   with patch.dict(os.environ,{'HOME':str(home),'XDG_DATA_HOME':str(data)}):
    with self.assertRaises(ValueError):removal.remove_menu(link,'keep',home)
   self.assertTrue(link.is_symlink());self.assertEqual(target.read_text(),'keep')

if __name__=='__main__':unittest.main()
