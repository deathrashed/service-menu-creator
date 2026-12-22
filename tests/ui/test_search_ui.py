import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QLineEdit,QMainWindow,QTreeWidget
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';folder=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';folder.mkdir(parents=True)
 for file,cat,name in [('a.desktop','Image','Convert PNG'),('b.desktop','Files','Backup')]:
  (folder/file).write_text(f'[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=run;\nX-KDE-Submenu={cat}\n\n[Desktop Action run]\nName={name}\nExec=/bin/true %F\n')
 old=QApplication.exec;result=[]
 def run(app):
  def go():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));search=next(x for x in w.findChildren(QLineEdit) if x.accessibleName()=='Search Menus');tree=w.findChild(QTreeWidget);search.setText('CoNvErT')
    groups={tree.topLevelItem(i).text(0):tree.topLevelItem(i) for i in range(tree.topLevelItemCount())};assert not groups['Image'].isHidden() and groups['Files'].isHidden();search.clear();assert not groups['Files'].isHidden();result.append('Sidebar search filters without changing saved menus')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,go);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
