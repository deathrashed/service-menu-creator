import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QFormLayout,QLabel,QMainWindow
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';old=QApplication.exec;result=[]
 def run(app):
  def go():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));status=next(x for x in w.findChildren(QLabel) if x.accessibleName()=='Change Status');f=next(x for x in w.findChildren(QFormLayout) if x.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Action Name');f.itemAt(0,QFormLayout.ItemRole.FieldRole).widget().setText('Draft');assert 'Unsaved' in status.text();result.append('Footer reports unsaved changes')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,go);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
