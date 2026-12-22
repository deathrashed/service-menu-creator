import importlib.machinery,importlib.util,tempfile,unittest
from pathlib import Path
S=Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'
loader=importlib.machinery.SourceFileLoader('creator',str(S));spec=importlib.util.spec_from_loader(loader.name,loader);creator=importlib.util.module_from_spec(spec)
class TestCreator(unittest.TestCase):
 @classmethod
 def setUpClass(cls):loader.exec_module(creator)
 def test_installs_readable_form_as_valid_desktop_file(self):
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)/'custom.desktop';creator.install(dest,{'name':'Open Report','program':'/tmp/My Tool','arguments':'--verbose','targets':'both','selection':'all','submenu':'Files','icon':'document-open','top':False},False)
   text=dest.read_text();self.assertIn('X-KDE-Submenu=Files',text);self.assertIn('Name=Open Report',text);self.assertIn('Exec="/tmp/My Tool" "--verbose" %F',text);self.assertTrue(dest.stat().st_mode & 0o111)
 def test_will_not_overwrite_unmanaged_menus(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text('keep')
   with self.assertRaises(FileExistsError):creator.install(p,{'name':'A','program':'/bin/true','arguments':'','targets':'both','selection':'all','submenu':'','icon':'','top':False},False)
   self.assertEqual(p.read_text(),'keep')
 def test_group_supports_order_separator_and_icons(self):
  import base64,configparser,json
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'group.desktop';data={'name':'Tools','program':'/bin/true','arguments':'','targets':'both','selection':'all','submenu':'Tools','icon':'folder','top':False,'actions':[{'name':'Zulu','program':'/bin/true','arguments':'','selection':'all','icon':'edit-copy'},{'separator':True},{'name':'Alpha','program':'/bin/false','arguments':'','selection':'one','icon':'document-open'}]}
   creator.install(p,data,False);c=configparser.ConfigParser(interpolation=None);c.optionxform=str;c.read(p);items=c['Desktop Entry']['Actions'].split(';');self.assertEqual(items[:3],['item000','_SEPARATOR_','item002']);self.assertEqual(c['Desktop Action item000']['Name'],'Zulu');self.assertEqual(c['Desktop Action item002']['Name'],'Alpha');self.assertEqual(c['Desktop Action item002']['Icon'],'document-open');self.assertIn('%f',c['Desktop Action item002']['Exec'])
   self.assertEqual(creator.read_managed(p)['actions'],data['actions'])
 def test_rejects_leading_separator(self):
  data={'name':'Tools','targets':'both','submenu':'Tools','icon':'','top':False,'actions':[{'separator':True}]}
  with self.assertRaises(ValueError):creator.build(data)
