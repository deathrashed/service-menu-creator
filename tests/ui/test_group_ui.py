import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QFormLayout,QMainWindow,QPushButton,QListWidget,QMessageBox
l=importlib.machinery.SourceFileLoader('creator',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));s=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(s);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['XDG_DATA_HOME']=d; original=QApplication.exec;result=[]
 def run(app):
  def interact():
   try:
    w=next(w for w in app.topLevelWidgets() if isinstance(w,QMainWindow));buttons={b.text():b for b in w.findChildren(QPushButton)};forms=w.findChildren(QFormLayout);f=next(x for x in forms if x.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Action Name')
    name=f.itemAt(0,QFormLayout.ItemRole.FieldRole).widget();program=f.itemAt(2,QFormLayout.ItemRole.FieldRole).layout().itemAt(0).widget()
    name.setText('Zulu');program.setText('/usr/bin/true');buttons['Separator'].click();buttons['Add'].click();name.setText('Alpha');program.setText('/usr/bin/false')
    lists=w.findChildren(QListWidget);print('list counts',[x.count() for x in lists],flush=True);actionlist=next(x for x in lists if x.count()==3);print('items',actionlist.count(),[actionlist.item(i).text() for i in range(actionlist.count())],flush=True);assert actionlist.count()==3;buttons['Move Up'].click();assert actionlist.item(1).text()=='Alpha';buttons['Move Down'].click();assert actionlist.item(2).text()=='Alpha'
    buttons['Save Menu'].click();path=Path(d)/'kio/servicemenus/created-files.desktop';assert path.exists();data=m.read_managed(path);print('saved',data['actions'],flush=True);assert [x.get('name','separator') for x in data['actions']]==['Zulu','separator','Alpha'];
    QMessageBox.question=lambda *args:QMessageBox.StandardButton.Yes
    menu_list=next(x for x in lists if x is not actionlist);menu_list.setCurrentRow(0);assert actionlist.count()==3 and buttons['Save Menu'].isEnabled();actionlist.setCurrentRow(0);name.setText('Zulu Edited');buttons['Save Menu'].click();assert [x.get('name','separator') for x in m.read_managed(path)['actions']]==['Zulu Edited','separator','Alpha'];result.append('Creator form added, ordered and saved actions and a separator')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,interact);QTimer.singleShot(5000,app.quit);return original()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
