import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QMainWindow,QTreeWidget,QMessageBox
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';menus=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';menus.mkdir(parents=True)
 nested=menus/'nested.desktop';data={'name':'Group','submenu':'Group','targets':'both','icon':'','nested':True,'top':False,'actions':[{'name':'Nested Action','program':'/bin/true','arguments':'','selection':'all','icon':''}]};m.install(nested,data)
 standard=menus/'standard.desktop';standard.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;inode/directory;\nActions=run;\nX-KDE-Submenu=Files\n\n[Desktop Action run]\nName=Standard Action\nExec=/bin/true %F\n');old=QApplication.exec;result=[]
 def run(app):
  def go():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def find(node,text):
     if node.text(0)==text:return node
     for i in range(node.childCount()):
      v=find(node.child(i),text)
      if v:return v
    src=next(find(tree.topLevelItem(i),'Nested Action') for i in range(tree.topLevelItemCount()) if find(tree.topLevelItem(i),'Nested Action'));dst=next(tree.topLevelItem(i) for i in range(tree.topLevelItemCount()) if tree.topLevelItem(i).text(0)=='Files');tree.setCurrentItem(src)
    warnings=[];QMessageBox.warning=lambda *args:(warnings.append(args[2]) or QMessageBox.StandardButton.Ok);assert not tree.move_handler(src,dst);assert warnings and 'standard' in warnings[0];assert m.read_managed(nested)==data;result.append('Nested-to-standard drop is rejected without changes')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,go);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
