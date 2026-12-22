import importlib.machinery,importlib.util,os,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
loader=importlib.machinery.SourceFileLoader('editor',str(ROOT/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(loader.name,loader);m=importlib.util.module_from_spec(spec);loader.exec_module(m)
@unittest.skipUnless(os.environ.get('SMC_TEST_HARNESS') and os.environ.get('SMC_TEST_PLUGIN_PATH'), 'built KDE harness and plugin required')
class PluginIntegration(unittest.TestCase):
 def test_nested_order_and_selection_count(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);data=root/'xdg';folder=data/'kio/servicemenus';folder.mkdir(parents=True);a=root/'file 1.txt';b=root/'file 2.txt';a.write_text('x');b.write_text('y')
   def write(filename,name,order,minimum):
    fields={'name':'Tests','targets':'files','submenu':'Tests','icon':'folder','top':False,'nested':True,'order':order,'min':minimum,'actions':[{'name':name,'program':'/usr/bin/true','arguments':'','selection':'all','icon':'document-open','subcategory':'Inner/Deep'}]};m.install(folder/filename,fields)
   write('a.desktop','Late',10,1);write('z.desktop','Early',-10,2)
   env=os.environ|{'QT_QPA_PLATFORM':'offscreen','QT_PLUGIN_PATH':os.environ['SMC_TEST_PLUGIN_PATH'],'XDG_DATA_HOME':str(data)};harness=os.environ['SMC_TEST_HARNESS']
   one=subprocess.check_output([harness,str(a)],env=env,text=True);self.assertIn('Late',one);self.assertNotIn('Early',one)
   two=subprocess.check_output([harness,str(a),str(b)],env=env,text=True);self.assertIn('Custom Actions',two);self.assertIn('Inner',two);self.assertIn('Deep',two);self.assertLess(two.index('Early'),two.index('Late'))
 def test_exact_counts_and_missing_required_program(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);datahome=root/'xdg';folder=datahome/'kio/servicemenus';folder.mkdir(parents=True);files=[]
   for n in range(3):p=root/f'{n}.txt';p.write_text('x');files.append(p)
   base={'name':'Checks','targets':'files','submenu':'Checks','icon':'folder','top':False,'nested':True,'required':'1,3','actions':[{'name':'Allowed','program':'/usr/bin/true','arguments':'','selection':'all','icon':'document-open','subcategory':''}]};m.install(folder/'one.desktop',base);blocked=dict(base);blocked['tryexec']='/no/such/program';blocked['actions']=[dict(base['actions'][0],name='Blocked')];m.install(folder/'two.desktop',blocked)
   env=os.environ|{'QT_QPA_PLATFORM':'offscreen','QT_PLUGIN_PATH':os.environ['SMC_TEST_PLUGIN_PATH'],'XDG_DATA_HOME':str(datahome)};harness=os.environ['SMC_TEST_HARNESS']
   one=subprocess.check_output([harness,*map(str,files[:1])],env=env,text=True);two=subprocess.check_output([harness,*map(str,files[:2])],env=env,text=True);three=subprocess.check_output([harness,*map(str,files)],env=env,text=True)
   self.assertIn('Allowed',one);self.assertNotIn('Blocked',one);self.assertNotIn('Allowed',two);self.assertIn('Allowed',three)
