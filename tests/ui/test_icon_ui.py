import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QDialog,QLineEdit,QPushButton,QTabWidget,QListWidget
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;app=QApplication([]);state={'tries':0}
 def begin():
  dialog=next(x for x in app.topLevelWidgets() if isinstance(x,QDialog));tabs=dialog.findChild(QTabWidget);tabs.setCurrentIndex(1);q=next(x for x in dialog.findChildren(QLineEdit) if x.placeholderText()=='Search Iconify');q.setText('folder');next(x for x in dialog.findChildren(QPushButton) if x.text()=='Search').click();QTimer.singleShot(300,poll)
 def poll():
  dialog=next(x for x in app.topLevelWidgets() if isinstance(x,QDialog));lists=dialog.findChildren(QListWidget);remote=lists[-1]
  for i in range(remote.count()):
   item=remote.item(i)
   if item.data(257):remote.setCurrentItem(item);dialog.accept();return
  state['tries']+=1
  if state['tries']>=40:dialog.reject();return
  QTimer.singleShot(300,poll)
 QTimer.singleShot(0,begin);chosen=m.pick_icon(None);assert chosen and Path(chosen).is_file(),(chosen,state);assert Path(chosen).read_text().lstrip().startswith('<svg');print('Iconify search, preview and selection succeeded')
