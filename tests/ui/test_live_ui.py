import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QMainWindow,QFormLayout,QTreeWidget,QPushButton,QListWidget
l=importlib.machinery.SourceFileLoader('editor',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';old=QApplication.exec;result=[]
 def run(app):
  def start():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));forms=w.findChildren(QFormLayout);action=next(x for x in forms if x.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Action Name');group=next(x for x in forms if x.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Menu Type')
    def field(form,label):
     for i in range(form.rowCount()):
      x=form.itemAt(i,QFormLayout.ItemRole.LabelRole)
      if x and x.widget() and x.widget().text()==label:return form.itemAt(i,QFormLayout.ItemRole.FieldRole)
     raise AssertionError(label)
    nested=field(group,'Menu Type').widget();nested.setChecked(True)
    name=field(action,'Action Name').widget();name.setText('Sample Action')
    program=field(action,'Program').layout().itemAt(0).widget();program.setText('/tmp/a script.py')
    runner=field(action,'Run As').widget();runner.setCurrentIndex(runner.findData('python'))
    sub=field(action,'Subcategory').widget();sub.setText('Convert/PNG')
    QTimer.singleShot(400,verify)
   except Exception as e:result.append(e);app.quit()
  def verify():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def find(items,text):return next(x for x in items if x.text(0)==text)
    roots=[tree.topLevelItem(i) for i in range(tree.topLevelItemCount())];root=find(roots,'Custom Actions');category=find([root.child(i) for i in range(root.childCount())],'Files');a=find([category.child(i) for i in range(category.childCount())],'Convert');b=find([a.child(i) for i in range(a.childCount())],'PNG');find([b.child(i) for i in range(b.childCount())],'Sample Action')
    buttons={x.text():x for x in w.findChildren(QPushButton)};buttons['Duplicate'].click();QTimer.singleShot(400,verify_duplicate)
   except Exception as e:result.append(e);app.quit()
  def verify_duplicate():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget)
    def texts(item):return [item.text(0)]+sum([texts(item.child(i)) for i in range(item.childCount())],[])
    labels=sum([texts(tree.topLevelItem(i)) for i in range(tree.topLevelItemCount())],[]);assert 'Sample Action Copy' in labels,labels
    buttons={x.text():x for x in w.findChildren(QPushButton)};buttons['Save Menu'].click();path=Path(d)/'.local/share/kio/servicemenus/created-files.desktop';assert path.exists();data=m.read_managed(path);assert data['nested'] and data['actions'][0]['runner']=='python' and data['actions'][0]['subcategory']=='Convert/PNG';result.append('Live nested preview, duplication, runner and save work')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,start);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
