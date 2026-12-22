import importlib.machinery,importlib.util,os,tempfile
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication,QComboBox,QMainWindow,QPlainTextEdit,QTreeWidget,QFormLayout,QRadioButton,QRadioButton
l=importlib.machinery.SourceFileLoader('creator',str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator'));spec=importlib.util.spec_from_loader(l.name,l);m=importlib.util.module_from_spec(spec);l.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 os.environ['HOME']=d;os.environ['XDG_DATA_HOME']=d+'/.local/share';folder=Path(os.environ['XDG_DATA_HOME'])/'kio/servicemenus';folder.mkdir(parents=True);path=folder/'unhelpful-name.desktop';path.write_text('[Desktop Entry]\nType=Service\nMimeType=image/png;\nActions=test;\nX-KDE-Submenu=Image\n\n[Desktop Action test]\nName=Convert to Sample\nIcon=__ICON__\nExec=/usr/bin/true %F\n'.replace('__ICON__', str(Path(__file__).resolve().parents[2]/'src/Service-Menu-Creator-Resources/chevron-down.svg')))
 old=QApplication.exec;result=[]
 def run(app):
  def interact():
   try:
    w=next(x for x in app.topLevelWidgets() if isinstance(x,QMainWindow));tree=w.findChild(QTreeWidget);assert tree.isVisible();root=tree.topLevelItem(0);assert root.text(0)=='Image';child=root.child(0);assert child.text(0)=='Convert to Sample';assert not child.icon(0).isNull();tree.setCurrentItem(child)
    forms=w.findChildren(QFormLayout);name=next(f for f in forms if f.itemAt(0,QFormLayout.ItemRole.LabelRole).widget().text()=='Action Name').itemAt(0,QFormLayout.ItemRole.FieldRole).widget();assert name.text()=='Convert to Sample'
    source_button=next(x for x in w.findChildren(QRadioButton) if x.text()=='Source');source_button.click();source=w.findChild(QPlainTextEdit);assert source.isVisible() and '[Desktop Action test]' in source.toPlainText();next(x for x in w.findChildren(QRadioButton) if x.text()=='Formatted').click();assert tree.isVisible();result.append('Formatted names and icons, selection and source toggle work')
   except Exception as e:
    import traceback;traceback.print_exc();result.append(e)
   app.quit()
  QTimer.singleShot(0,interact);QTimer.singleShot(5000,app.quit);return old()
 QApplication.exec=run
 try:m.main()
 except SystemExit as e:assert e.code==0
 assert result and isinstance(result[0],str),repr(result);print(result[0])
