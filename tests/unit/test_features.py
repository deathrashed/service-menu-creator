import configparser,importlib.machinery,importlib.util,tempfile,unittest
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator';loader=importlib.machinery.SourceFileLoader('editor',str(p));spec=importlib.util.spec_from_loader(loader.name,loader);m=importlib.util.module_from_spec(spec);loader.exec_module(m)
def data():return {'name':'Utilities','targets':'files','submenu':'Utilities','icon':'folder','top':False,'nested':True,'order':20,'min':1,'max':3,'protocols':'file','actions':[{'name':'Run Tool','program':'/tmp/my tool.py','arguments':'--verbose','selection':'all','icon':'document-open','runner':'python','terminal':False,'subcategory':'Scripts'},{'separator':True},{'name':'Open','program':'/bin/true','arguments':'','selection':'one','icon':'','runner':'direct','terminal':False,'subcategory':'Scripts'}]}
class TestFeatures(unittest.TestCase):
 def test_nested_output_and_interpreter_and_flags(self):
  c=configparser.ConfigParser(interpolation=None);c.optionxform=str;c.read_string(m.build(data()));e=c['Desktop Entry'];self.assertEqual(e['Actions'],'');self.assertEqual(e['X-SMC-NestedMenu'],'true');self.assertEqual(e['X-SMC-Order'],'20');self.assertEqual(e['X-KDE-MinNumberOfUrls'],'1');self.assertEqual(e['X-KDE-MaxNumberOfUrls'],'3');self.assertEqual(c['Desktop Action item000']['X-SMC-Submenu'],'Scripts');self.assertEqual(c['Desktop Action item000']['Exec'],'"/usr/bin/python3" "/tmp/my tool.py" "--verbose" %F');self.assertNotEqual(c['Desktop Action item000']['X-SMC-Section'],c['Desktop Action item002']['X-SMC-Section'])
 def test_rejects_impossible_limits(self):
  d=data();d['min']=3;d['max']=1
  with self.assertRaises(ValueError):m.build(d)
 def test_nested_round_trip(self):
  d=data()
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'menu.desktop';m.install(p,d);self.assertEqual(m.read_managed(p),d)
 def test_external_visibility_options_preserve_unrelated_data(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=image/png;\nActions=run;\nX-KDE-Submenu=Image\nX-Other=keep\n\n[Desktop Action run]\nName=Run\nExec=/bin/true %F\n')
   fields,state=m.read_external(p,Path(d));fields.update(mimetypes='image/jpeg;',targets='custom',min=2,max=4,protocols='file,ftp',tryexec='/bin/true');m.save_external(p,fields,state,Path(d));raw=p.read_text();self.assertIn('MimeType=image/jpeg;',raw);self.assertIn('X-KDE-MinNumberOfUrls=2',raw);self.assertIn('X-KDE-MaxNumberOfUrls=4',raw);self.assertIn('X-KDE-Protocols=file,ftp',raw);self.assertIn('TryExec=/bin/true',raw);self.assertIn('X-Other=keep',raw)
 def test_drag_moves_nested_action_between_categories(self):
  rows=[{'name':'First','category':'','subcategory':''},{'name':'Second','category':'','subcategory':''}]
  category=m.move_draft_action(rows,0,None,'Video','Editing','Files',True)
  self.assertEqual(category,'Files');self.assertEqual(rows[0]['category'],'Video');self.assertEqual(rows[0]['subcategory'],'Editing');self.assertEqual(rows[1]['name'],'Second')
 def test_drag_reorders_without_losing_actions(self):
  rows=[{'name':'First'},{'name':'Second'}];m.move_draft_action(rows,0,1,'Files','','Files',False);self.assertEqual([x['name'] for x in rows],['Second','First'])
 def test_native_multi_action_cannot_silently_move_other_items(self):
  rows=[{'name':'First'},{'name':'Second'}]
  with self.assertRaises(ValueError):m.move_draft_action(rows,0,None,'Video','','Files',False)
 def test_cross_menu_copy_preserves_source_action_metadata(self):
  import copy
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);src=root/'src.desktop';dst=root/'dst.desktop';base='[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=run;\n\n[Desktop Action run]\nName=Action\nExec=/bin/true %F\nX-Extra={}\n'
   src.write_text(base.format('source'));dst.write_text(base.format('destination'));a,_=m.read_external(src,root);b,state=m.read_external(dst,root);item=copy.deepcopy(a['actions'][0]);item.pop('_key');item['name']='Copied';b['actions'].append(item);m.save_external(dst,b,state,root);raw=dst.read_text();self.assertIn('X-Extra=source',raw);self.assertIn('X-Extra=destination',raw)
 def test_move_existing_action_to_another_category_preserves_siblings(self):
  with tempfile.TemporaryDirectory() as d:
   home=Path(d);p=home/'.local/share/kio/servicemenus/source.desktop';p.parent.mkdir(parents=True)
   p.write_text('[Desktop Entry]\nType=Service\nMimeType=image/png;\nActions=one;two;\nX-KDE-Submenu=Image\nX-KDE-MaxNumberOfUrls=1\n\n[Desktop Action one]\nName=One\nExec=/bin/true %F\nX-Extra=keep\n\n[Desktop Action two]\nName=Two\nExec=/bin/false %f\n');p.chmod(0o755)
   dest=m.move_existing_action(p,0,'Files',home);left,_=m.read_external(p,home);moved,_=m.read_external(dest,home)
   self.assertEqual([x['name'] for x in left['actions']],['Two']);self.assertEqual([x['name'] for x in moved['actions']],['One']);self.assertEqual(moved['submenu'],'Files');self.assertIn('X-Extra=keep',dest.read_text());self.assertIn('MimeType=image/png;',dest.read_text());self.assertIn('X-KDE-MaxNumberOfUrls=1',dest.read_text());self.assertTrue(list((home/'.local/state/service-menu-creator/backups').glob('*/installed.desktop')))
 def test_move_refuses_when_source_changed_since_opening(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=x;y;\n\n[Desktop Action x]\nName=X\nExec=/bin/true\n\n[Desktop Action y]\nName=Y\nExec=/bin/true\n');before=p.read_text();p.write_text(before+'# changed\n')
   with self.assertRaises(ValueError):m.move_existing_action(p,0,'Files',Path(d),expected=before)
   self.assertEqual(p.read_text(),before+'# changed\n')
 def test_move_from_managed_group_removes_dangling_separator(self):
  with tempfile.TemporaryDirectory() as d:
   home=Path(d);p=home/'group.desktop';fields={'name':'Files','targets':'files','submenu':'Files','icon':'folder','top':False,'actions':[{'name':'One','program':'/bin/true','arguments':'','selection':'all','icon':''},{'separator':True},{'name':'Two','program':'/bin/true','arguments':'','selection':'all','icon':''}]};m.install(p,fields)
   dest=m.move_existing_action(p,2,'Image',home);self.assertEqual([a.get('name') for a in m.read_managed(p)['actions']],['One']);self.assertEqual(m.read_managed(dest)['submenu'],'Image')
 def test_external_source_preview_does_not_write(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=run;\n\n[Desktop Action run]\nName=Before\nExec=/bin/true %F\n');before=p.read_text();fields,state=m.read_external(p,Path(d));fields['actions'][0]['name']='After';rendered=m.save_external(p,fields,state,Path(d),preview=True);self.assertIn('Name=After',rendered);self.assertEqual(p.read_text(),before);self.assertFalse((Path(d)/'.local/state').exists())
 def test_existing_group_loads_in_kde_display_order(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=z;a;\n\n[Desktop Action z]\nName=Last\nExec=/bin/true %F\n\n[Desktop Action a]\nName=First\nExec=/bin/true %F\n');fields,state=m.read_external(p,Path(d));self.assertEqual([x['name'] for x in fields['actions']],['First','Last']);fields['actions'][0]['icon']='folder';m.save_external(p,fields,state,Path(d));self.assertIn('Actions=a;z;',p.read_text());self.assertIn('[Desktop Action a]',p.read_text())
 def test_exact_selection_count_can_be_a_list(self):
  fields=data();fields['min']=0;fields['max']=0;fields['required']='1,3';text=m.build(fields);self.assertIn('X-KDE-RequiredNumberOfUrls=1,3',text)
 def test_new_menu_uses_an_available_filename(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'created-files.desktop').write_text('original');(root/'created-files-2.desktop').write_text('original 2');p=m.new_menu_path(root,'Files');self.assertEqual(p.name,'created-files-3.desktop');self.assertEqual((root/'created-files.desktop').read_text(),'original')
 def test_priority_is_configurable_and_preserved(self):
  fields=data();fields['nested']=False;fields['priority']='Important';self.assertIn('X-KDE-Priority=Important',m.build(fields))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=run;\nX-KDE-Priority=Important\n\n[Desktop Action run]\nName=Run\nExec=/bin/true %F\n');f,state=m.read_external(p,Path(d));self.assertEqual(f['priority'],'Important');f['actions'][0]['name']='Changed';m.save_external(p,f,state,Path(d));self.assertIn('X-KDE-Priority=Important',p.read_text())
 def test_move_adopts_target_placement_without_moving_siblings(self):
  with tempfile.TemporaryDirectory() as d:
   home=Path(d);p=home/'menu.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=one;two;\nX-KDE-Submenu=Compress\nX-KDE-Priority=TopLevel\n\n[Desktop Action one]\nName=One\nExec=/bin/true %F\n\n[Desktop Action two]\nName=Two\nExec=/bin/true %F\n');p.chmod(0o755)
   dest=m.move_existing_action(p,0,'Files',home,priority='');moved,_=m.read_external(dest,home);remaining,_=m.read_external(p,home);self.assertEqual(moved['priority'],'');self.assertEqual(remaining['priority'],'TopLevel')
