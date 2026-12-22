import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QFormLayout,QMainWindow,QPushButton,QListWidget,QMessageBox
l=importlib.machinery.SourceFileLoader('creator',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';folder=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';folder.mkdir(parents=True);path=folder/'foreign.desktop'
 before='[Desktop Entry]\nType=Service\nMimeType=image/png;\nActions=test;\nX-KDE-Submenu=Image\n\n[Desktop Action test]\nName=Before\nName[fr]=Avant\nExec=/usr/bin/true %F\n';path.write_text(before)
 original=QApplication.exec;result=[];confirm=[]
 def run(app):
  def interact():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));lists=w.findChildren(QListWidget);listing=next(x for x in lists if any(x.item(i).text()=='foreign.desktop' for i in range(x.count())));listing.setCurrentRow(0)
    buttons={b.text():b for b in w.findChildren(QPushButton)};assert buttons['Save Menu'].isEnabled();forms=w.findChildren(QFormLayout);name=next(f for f in forms if f.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Action Name').itemAt(0,QFormLayout.ItemRole.FieldRole).widget();name.setText('After')
    QMessageBox.question=lambda *args:(confirm.append('cancel') or QMessageBox.StandardButton.No);buttons['Save Menu'].click();assert path.read_text()==before
    QMessageBox.question=lambda *args:(confirm.append('save') or (result.append(args[2]) if 'Translated labels' in args[2] else None) or QMessageBox.StandardButton.Yes);buttons['Save Menu'].click();assert 'Name=After' in path.read_text();assert 'MimeType=image/png;' in path.read_text();assert confirm==['cancel','save'];assert list((Path(d)/'.local/state/service-menu-creator/backups').glob('*/installed.desktop'));result.append('Confirmed cancellation, saving and backup')
   except Exception as e:result.append(e)
   app.quit()
  QTimer.singleShot(0,interact);QTimer.singleShot(5000,app.quit);return original()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and 'Translated labels' in result[0] and result[-1]=='Confirmed cancellation, saving and backup',repr(result);print('Saving warns when translated names remain')
