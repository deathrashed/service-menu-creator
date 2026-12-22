import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QComboBox,QMainWindow,QPlainTextEdit,QTreeWidget,QFormLayout,QRadioButton,QRadioButton
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';menus=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';menus.mkdir(parents=True);p=menus/'file.desktop';before='[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=run;\nX-KDE-Submenu=Files\n\n[Desktop Action run]\nName=Before\nExec=/bin/true %F\n';p.write_text(before);old=QApplication.exec;result=[]
 def run(app):
  def begin():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def find(node,text):
     if node.text(0)==text:return node
     for i in range(node.childCount()):
      v=find(node.child(i),text)
      if v:return v
    item=next(find(tree.topLevelItem(i),'Before') for i in range(tree.topLevelItemCount()) if find(tree.topLevelItem(i),'Before'));tree.setCurrentItem(item)
    f=next(f for f in w.findChildren(QFormLayout) if f.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Action Name');f.itemAt(0,QFormLayout.ItemRole.FieldRole).widget().setText('After')
    QTimer.singleShot(400,check)
   except Exception as e:result.append(e);app.quit()
  def check():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def labels(node):return [node.text(0)]+sum([labels(node.child(i)) for i in range(node.childCount())],[])
    assert 'After' in sum([labels(tree.topLevelItem(i)) for i in range(tree.topLevelItemCount())],[])
    source_button=next(x for x in w.findChildren(QRadioButton) if x.text()=='Source');source_button.click();raw=w.findChild(QPlainTextEdit).toPlainText();assert 'Name=After' in raw;assert p.read_text()==before;result.append('Formatted and source previews update without writing')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,begin);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
