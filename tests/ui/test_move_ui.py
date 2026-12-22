import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QMainWindow,QTreeWidget,QMessageBox
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';menus=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';menus.mkdir(parents=True)
 p=menus/'image.desktop';p.write_text('[Desktop Entry]\nType=Service\nMimeType=image/png;\nActions=one;two;\nX-KDE-Submenu=Image\nX-KDE-Priority=TopLevel\n\n[Desktop Action one]\nName=One\nExec=/bin/true %F\nX-Extra=keep\n\n[Desktop Action two]\nName=Two\nExec=/bin/true %F\n');p.chmod(0o755)
 q=menus/'files.desktop';q.write_text('[Desktop Entry]\nType=Service\nMimeType=all/allfiles;\nActions=file;\nX-KDE-Submenu=Files\n\n[Desktop Action file]\nName=Existing\nExec=/bin/true %F\n');q.chmod(0o755)
 old=QApplication.exec;result=[]
 def run(app):
  def go():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def find(item,text):
     if item.text(0)==text:return item
     for i in range(item.childCount()):
      v=find(item.child(i),text)
      if v:return v
    src=next(find(tree.topLevelItem(i),'One') for i in range(tree.topLevelItemCount()) if find(tree.topLevelItem(i),'One'));dst=next(tree.topLevelItem(i) for i in range(tree.topLevelItemCount()) if tree.topLevelItem(i).text(0)=='Files');tree.setCurrentItem(src)
    QMessageBox.question=lambda *args:QMessageBox.StandardButton.Yes
    assert tree.move_handler(src,dst);new=list(menus.glob('moved-*.desktop'));assert len(new)==1;assert 'X-Extra=keep' in new[0].read_text();data,_=m.read_external(p,Path(d));assert [x['name'] for x in data['actions']]==['Two'];data,_=m.read_external(new[0],Path(d));assert data['submenu']=='Files' and data['mimetypes']=='image/png;' and data['priority']=='';result.append('Confirmed sidebar move preserved source conditions and other actions')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,go);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
