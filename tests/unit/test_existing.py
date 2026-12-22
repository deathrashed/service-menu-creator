import importlib.machinery,importlib.util,tempfile,unittest
from pathlib import Path
loader=importlib.machinery.SourceFileLoader('creator',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(loader.name,loader);creator=importlib.util.module_from_spec(spec);loader.exec_module(creator)
EXAMPLE='''# Retain this comment
[Desktop Entry]
Type=Service
MimeType=image/png;image/jpeg;
Actions=one;two;
X-KDE-Submenu=Image
X-Custom=keep

[Desktop Action one]
Name=First
Name[fr]=Premier
Icon=old-icon
Exec=/usr/bin/printf "%s" %F
X-CustomAction=preserve

[Desktop Action two]
Name=Second
Icon=second
Exec=/usr/bin/true
'''
class TestExisting(unittest.TestCase):
 def test_edit_existing_preserves_unknown_keys_and_commands(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'foreign.desktop';p.write_text(EXAMPLE)
   data,state=creator.read_external(p,root);data['actions'].reverse();data['actions'].insert(1,{'separator':True});data['actions'][0]['icon']='new-icon';creator.save_external(p,data,state,root)
   text=p.read_text();self.assertIn('MimeType=image/png;image/jpeg;',text);self.assertIn('# Retain this comment',text);self.assertIn('Name[fr]=Premier',text);self.assertIn('X-CustomAction=preserve',text);self.assertIn('Exec=/usr/bin/printf "%s" %F',text);self.assertIn('Icon=new-icon',text);self.assertIn('_SEPARATOR_',text)
   updated,_=creator.read_external(p,root);self.assertEqual([x.get('name','-') for x in updated['actions']],['Second','-','First'])
 def test_template_and_installed_file_remain_in_sync(self):
  with tempfile.TemporaryDirectory() as d:
   home=Path(d);base=home/'Scripts/dolphin';template=base/'menus/example.desktop';template.parent.mkdir(parents=True);template.write_text(EXAMPLE.replace('/usr/bin/true','"@DOLPHIN@/tool"'))
   dest=home/'.local/share/kio/servicemenus/example.desktop';dest.parent.mkdir(parents=True);marker=f'# Installed by {base}/apply-dolphin-menus.sh; edit the template in {base}/menus instead.\n';dest.write_text(marker+template.read_text().replace('@DOLPHIN@',str(base)))
   data,state=creator.read_external(dest,home);data['actions'][0]['name']='Changed';creator.save_external(dest,data,state,home)
   self.assertEqual(dest.read_text(),marker+template.read_text().replace('@DOLPHIN@',str(base)));self.assertIn('"@DOLPHIN@/tool"',template.read_text());self.assertIn('Name=Changed',template.read_text())
 def test_stale_files_not_overwritten(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text(EXAMPLE);data,state=creator.read_external(p,Path(d));p.write_text('someone else changed it')
   with self.assertRaises(ValueError):creator.save_external(p,data,state,Path(d))
   self.assertEqual(p.read_text(),'someone else changed it')
 def test_existing_trailing_separator_is_preserved(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text(EXAMPLE.replace('Actions=one;two;','Actions=one;two;_SEPARATOR_;'));data,state=creator.read_external(p,Path(d));data['actions'][0]['icon']='another-icon';creator.save_external(p,data,state,Path(d));self.assertIn('Actions=one;two;_SEPARATOR_;',p.read_text())
 def test_changes_command_and_keeps_selection(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text(EXAMPLE);data,state=creator.read_external(p,Path(d));action=data['actions'][1];action['program']='/bin/echo';action['arguments']='"hello world"';action['selection']='one';creator.save_external(p,data,state,Path(d));text=p.read_text();self.assertIn('Exec="/bin/echo" "hello world" %f',text);self.assertIn('Exec=/usr/bin/printf "%s" %F',text)
 def test_appending_a_new_action_preserves_old_sections(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text(EXAMPLE);data,state=creator.read_external(p,Path(d));data['actions'].append({'name':'Third','program':'/bin/true','arguments':'','selection':'none','icon':'help-about'});creator.save_external(p,data,state,Path(d));updated,_=creator.read_external(p,Path(d));self.assertEqual([x['name'] for x in updated['actions']],['First','Second','Third']);self.assertIn('X-CustomAction=preserve',p.read_text())
 def test_different_template_and_installed_settings_are_preserved(self):
  with tempfile.TemporaryDirectory() as d:
   home=Path(d);base=home/'Scripts/dolphin';template=base/'menus/example.desktop';template.parent.mkdir(parents=True);template.write_text(EXAMPLE)
   dest=home/'.local/share/kio/servicemenus/example.desktop';dest.parent.mkdir(parents=True);marker=f'# Installed by {base}/apply-dolphin-menus.sh; edit the template in {base}/menus instead.\n';dest.write_text(marker+EXAMPLE.replace('Icon=old-icon','Icon=custom-icon'))
   data,state=creator.read_external(dest,home);data['actions'][0]['name']='Changed';creator.save_external(dest,data,state,home)
   self.assertIn('Icon=old-icon',template.read_text());self.assertIn('Icon=custom-icon',dest.read_text());self.assertIn('Name=Changed',template.read_text());self.assertIn('Name=Changed',dest.read_text())
