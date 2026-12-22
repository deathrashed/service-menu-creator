#include <QApplication>
#include <QMenu>
#include <QUrl>
#include <QTimer>
#include <KFileItemActions>
#include <KFileItemListProperties>
#include <iostream>
void dump(QMenu *menu, int depth=0) {
 for (auto action : menu->actions()) {
  std::cout << std::string(depth*2, ' ') << (action->isSeparator() ? "---" : action->text().toStdString()) << " [icon=" << action->icon().name().toStdString() << ",null=" << action->icon().isNull() << "]\n";
  if (action->menu()) dump(action->menu(),depth+1);
 }
}
int main(int argc, char **argv) {
 QApplication app(argc,argv); app.setQuitOnLastWindowClosed(false); if (argc<2) return 1;
 KFileItemList items; for (int i=1; i<argc; ++i) items << KFileItem(QUrl::fromLocalFile(QString::fromLocal8Bit(argv[i])));
 QMenu menu;
 KFileItemActions actions; actions.setItemListProperties(KFileItemListProperties(items)); actions.setParentWidget(&menu); actions.addActionsTo(&menu,KFileItemActions::MenuActionSource::All); dump(&menu);
 std::function<QAction*(QMenu*)> find=[&](QMenu *m)->QAction* {for(auto a:m->actions()){if(a->text()==QStringLiteral("First Action"))return a;if(a->menu()){auto child=find(a->menu());if(child)return child;}}return nullptr;};
 if(qEnvironmentVariableIsSet("SMC_TRIGGER")){std::cerr << "test trigger scheduled\n";auto a=find(&menu);if(!a)return 3;QObject::connect(a,&QAction::triggered,[]{std::cerr<<"signal emitted\n";});QTimer::singleShot(0,a,[a]{std::cerr << "test triggering enabled="<<a->isEnabled()<<"\n";a->trigger();});QTimer::singleShot(1200,&app,&QCoreApplication::quit);return app.exec();}
}
