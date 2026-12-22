import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QMainWindow,QMessageBox,QPushButton,QTreeWidget
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';menus=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';menus.mkdir(parents=True);p=menus/'file.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=run;\nX-KDE-Submenu=Files\n\n[Desktop Action run]\nName=Example\nExec=/bin/true %F\n');p.chmod(0o755);other=Path(d)/'script.sh';other.write_text('keep');old=QApplication.exec;result=[]
 def run(app):
  def go():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def find(item,text):
     if item.text(0)==text:return item
     for i in range(item.childCount()):
      child=find(item.child(i),text)
      if child:return child
    item=next(find(tree.topLevelItem(i),'Example') for i in range(tree.topLevelItemCount()) if find(tree.topLevelItem(i),'Example'));tree.setCurrentItem(item)
    button=next(x for x in w.findChildren(QPushButton) if x.text()=='Remove Menu…');assert button.isEnabled()
    QMessageBox.question=lambda *args:QMessageBox.StandardButton.No;button.click();assert p.exists()
    QMessageBox.question=lambda *args:QMessageBox.StandardButton.Yes;button.click();assert not p.exists() and other.read_text()=='keep';assert list((Path(d)/'.local/state/service-menu-creator/backups').glob('*/installed.desktop'));result.append('Remove Menu requires confirmation and keeps a backup')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,go);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
