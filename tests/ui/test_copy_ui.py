import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QFormLayout,QMainWindow,QMessageBox,QPushButton,QTreeWidget
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';menus=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';menus.mkdir(parents=True)
 for file,name,extra in [('a.desktop','Source','source-value'),('b.desktop','Destination','destination-value')]:
  (menus/file).write_text(f'[Desktop Entry]\nType=Service\nMimeType=image/png;\nActions=run;\nX-KDE-Submenu=Image\n\n[Desktop Action run]\nName={name}\nExec=/bin/true %F\nX-Extra={extra}\n')
 old=QApplication.exec;result=[]
 def run(app):
  def go():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget);buttons={b.text():b for b in w.findChildren(QPushButton)}
    def find(node,text):
     if node.text(0)==text:return node
     for i in range(node.childCount()):
      v=find(node.child(i),text)
      if v:return v
    def item(text):return next(find(tree.topLevelItem(i),text) for i in range(tree.topLevelItemCount()) if find(tree.topLevelItem(i),text))
    tree.setCurrentItem(item('Source'));buttons['Copy'].click();tree.setCurrentItem(item('Destination'));buttons['Paste'].click();QMessageBox.question=lambda *args:QMessageBox.StandardButton.Yes;buttons['Save Menu'].click()
    text=(menus/'b.desktop').read_text();assert 'X-Extra=source-value' in text and 'X-Extra=destination-value' in text;fields,_=m.read_external(menus/'b.desktop',Path(d));assert len(fields['actions'])==2;result.append('Copy and paste preserves foreign action metadata')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,go);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
