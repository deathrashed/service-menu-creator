#include <KAbstractFileItemActionPlugin>
#include <KFileItemListProperties>
#include <KPluginFactory>
#include <KConfig>
#include <KConfigGroup>
#include <KAuthorized>
#include <KIO/DesktopExecParser>
#include <KService>
#include <QProcess>
#include <QRegularExpression>
#include <QAction>
#include <QMessageBox>
#include <algorithm>
#include <QDir>
#include <QFileInfo>
#include <QIcon>
#include <QMenu>
#include <QMimeDatabase>
#include <QStandardPaths>
#include <QUrl>
#include <QWidget>

class ServiceMenuCreatorPlugin : public KAbstractFileItemActionPlugin {
 Q_OBJECT
public:
 ServiceMenuCreatorPlugin(QObject *parent,const QVariantList &) : KAbstractFileItemActionPlugin(parent) {}
 QList<QAction *> actions(const KFileItemListProperties &items,QWidget *parent) override {
  const auto urls=items.urlList();if(urls.isEmpty())return {};
  for(const auto &url:urls)if(!url.isLocalFile())return {};
  auto *root=new QMenu(QStringLiteral("Custom Actions"),parent);root->setIcon(QIcon::fromTheme(QStringLiteral("applications-utilities")));
  QMap<QString,QMenu*> categories;QMap<QString,QMenu*> submenus;QMap<QMenu*,QString> lastSection;
  const QDir dir(QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation)+QStringLiteral("/kio/servicemenus"));QMimeDatabase db;
  QList<QPair<int,QString>> files;
  for(const auto &file:dir.entryList({QStringLiteral("*.desktop")},QDir::Files,QDir::Name)){
   KConfig config(dir.filePath(file),KConfig::SimpleConfig);KConfigGroup entry(&config,"Desktop Entry");
   if(entry.readEntry("X-SMC-NestedMenu",false))files.append({entry.readEntry("X-SMC-Order",0),file});
  }
  std::stable_sort(files.begin(),files.end(),[](const auto &a,const auto &b){return a.first<b.first;});
  for(const auto &record:files) {
   const auto &file=record.second;
   KConfig config(dir.filePath(file),KConfig::SimpleConfig);KConfigGroup entry(&config,"Desktop Entry");
   if(!entry.readEntry("X-SMC-NestedMenu",false)||!entry.readEntry("X-SMC-Enabled",true))continue;
   const auto tryExec=entry.readEntry("TryExec",QString());
   if(!tryExec.isEmpty()&&(tryExec.startsWith('/')?!QFileInfo(tryExec).isExecutable():QStandardPaths::findExecutable(tryExec).isEmpty()))continue;
   const auto keys=entry.readEntry("X-SMC-Actions",QString()).split(';',Qt::SkipEmptyParts);
   for(const auto &key:keys) {
    if(key==QStringLiteral("_SEPARATOR_")||!KAuthorized::authorizeAction(key))continue;
    KConfigGroup a(&config,QStringLiteral("Desktop Action ")+key);
    const auto authorized=a.readEntry("X-KDE-AuthorizeAction",entry.readEntry("X-KDE-AuthorizeAction",QStringList()));bool allowed=true;for(const auto &permission:authorized)if(!KAuthorized::authorizeAction(permission)){allowed=false;break;}if(!allowed)continue;
    const QString name=a.readEntry("Name",QString()),command=a.readEntry("Exec",QString());if(name.isEmpty()||command.isEmpty())continue;
    const auto types=a.readEntry("MimeType",entry.readEntry("MimeType",QString())).split(';',Qt::SkipEmptyParts);
    const auto exact=a.readEntry("X-KDE-RequiredNumberOfUrls",entry.readEntry("X-KDE-RequiredNumberOfUrls",QString())).split(',',Qt::SkipEmptyParts);int min=a.readEntry("X-KDE-MinNumberOfUrls",entry.readEntry("X-KDE-MinNumberOfUrls",0));int max=a.readEntry("X-KDE-MaxNumberOfUrls",entry.readEntry("X-KDE-MaxNumberOfUrls",0));
    if((!exact.isEmpty()&&!exact.contains(QString::number(urls.size())))||(min&&urls.size()<min)||(max&&urls.size()>max))continue;
    bool matches=true;
    for(const auto &url:urls) {
     QFileInfo info(url.toLocalFile());auto mime=info.isDir()?db.mimeTypeForName(QStringLiteral("inode/directory")):db.mimeTypeForFile(info,QMimeDatabase::MatchDefault);bool matched=false;
     for(const auto &type:types)if(type==QStringLiteral("all/all")||(type==QStringLiteral("all/allfiles")&&!info.isDir())||mime.name()==type||mime.inherits(type)||(type.endsWith(QStringLiteral("/*"))&&mime.name().startsWith(type.chopped(1)))){matched=true;break;}
     if(!matched){matches=false;break;}
    }
    if(!matches)continue;
    const QString category=a.readEntry("X-KDE-Submenu",entry.readEntry("X-KDE-Submenu",QStringLiteral("Other")));const QString sub=a.readEntry("X-SMC-Submenu",entry.readEntry("X-SMC-Submenu",QString()));const QString section=a.readEntry("X-SMC-Section",QString());
    auto icon=[](const QString &value){return value.startsWith('/')?QIcon(value):QIcon::fromTheme(value);};
    if(!categories.contains(category)){auto *menu=root->addMenu(icon(a.readEntry("X-SMC-CategoryIcon",entry.readEntry("Icon",QStringLiteral("folder")))),QString(category).replace('&',QStringLiteral("&&")));categories[category]=menu;}
    QMenu *target=categories[category];
    QString composite=category;
    for(const auto &part:sub.split('/',Qt::SkipEmptyParts)){
     composite+=QChar(0x1f)+part;
     if(!submenus.contains(composite))submenus[composite]=target->addMenu(icon(a.readEntry("X-SMC-SubmenuIcon",QStringLiteral("folder"))),QString(part).replace('&',QStringLiteral("&&")));
     target=submenus[composite];
    }
    if(lastSection.contains(target)&&lastSection[target]!=section&&!target->actions().isEmpty())target->addSeparator();lastSection[target]=section;
    const QString iconName=a.readEntry("Icon",QString());auto *action=target->addAction(icon(iconName),QString(name).replace('&',QStringLiteral("&&")));
    QObject::connect(action,&QAction::triggered,action,[name,iconName,command,urls,parent](){
     KService service(name,command,iconName);
     const bool oneAtATime=QRegularExpression(QStringLiteral("(?<!%)%(f|u)")).match(command).hasMatch();
     const int count=oneAtATime?urls.size():1;
     for(int i=0;i<count;++i){
      const QList<QUrl> selected=oneAtATime?QList<QUrl>{urls.at(i)}:urls;KIO::DesktopExecParser parser(service,selected);auto arguments=parser.resultingArguments();
      if(arguments.isEmpty()){QMessageBox::warning(parent,QStringLiteral("Cannot Run Action"),parser.errorMessage());return;}
      const auto program=arguments.takeFirst();if(!QProcess::startDetached(program,arguments)){QMessageBox::warning(parent,QStringLiteral("Cannot Run Action"),QStringLiteral("Could not start: ")+program);return;}
     }
    });
   }
  }
  if(root->actions().isEmpty()){delete root;return {};}
  return {root->menuAction()};
 }
};
K_PLUGIN_CLASS_WITH_JSON(ServiceMenuCreatorPlugin,"plugin.json")
#include "plugin.moc"
