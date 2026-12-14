"""Add the app's native UI to a freshly generated Capacitor Android project."""
from pathlib import Path
import shutil
import os
import xml.etree.ElementTree as tree
base = Path(__file__).resolve().parents[1]
native = base / 'native/android'
main = base / 'android/app/src/main'
java = main / 'java/com/ahmad/englishhub'
for p in (native/'java').glob('*.java'):
    shutil.copy2(p, java / p.name)
shutil.copytree(native/'res', main/'res', dirs_exist_ok=True)
ns = 'http://schemas.android.com/apk/res/android'
tree.register_namespace('android', ns)
A = lambda name: f'{{{ns}}}{name}'
f = main/'AndroidManifest.xml'; doc = tree.parse(f); root = doc.getroot()
if not any(x.get(A('name'))=='android.permission.RECORD_AUDIO' for x in root.findall('uses-permission')):
    tree.SubElement(root,'uses-permission',{A('name'):'android.permission.RECORD_AUDIO'})
queries = root.find('queries')
if queries is None:
    queries = tree.SubElement(root,'queries')
for service in ('android.speech.RecognitionService','android.intent.action.TTS_SERVICE'):
    if not any(x.get(A('name'))==service for x in queries.findall('intent/action')):
        tree.SubElement(tree.SubElement(queries,'intent'),'action',{A('name'):service})
app = root.find('application')
app.set(A('icon'),'@drawable/glow_launcher');app.set(A('roundIcon'),'@drawable/glow_launcher')
draw=main/'res/drawable-nodpi';draw.mkdir(exist_ok=True);shutil.copy2(base/'icons/icon-512.png',draw/'glow_launcher.png')
if not any(x.get(A('name'))=='.GlowWidgetProvider' for x in app.findall('receiver')):
    r = tree.SubElement(app, 'receiver', {A('name'):'.GlowWidgetProvider',A('exported'):'false',A('label'):'@string/glow_widget_label'})
    filt = tree.SubElement(r,'intent-filter')
    for name in ('android.appwidget.action.APPWIDGET_UPDATE','android.intent.action.DATE_CHANGED','android.intent.action.TIMEZONE_CHANGED','android.intent.action.TIME_SET'):
        tree.SubElement(filt,'action',{A('name'):name})
    tree.SubElement(r,'meta-data',{A('name'):'android.appwidget.provider',A('resource'):'@xml/glow_widget_info'})
tree.indent(doc);doc.write(f,encoding='utf-8',xml_declaration=True)

strings = main/'res/values/strings.xml'
doc=tree.parse(strings)
for elt in doc.getroot().findall('string'):
    if elt.get('name') in ('app_name','title_activity_main'):
        elt.text='Glow English Preview' if os.environ.get('GLOW_PREVIEW')=='1' else 'Glow English'
tree.indent(doc);doc.write(strings,encoding='utf-8',xml_declaration=True)
if os.environ.get('GLOW_PREVIEW')=='1':
    gradle=main.parent.parent/'build.gradle'
    code=gradle.read_text()
    if 'applicationIdSuffix ".preview"' not in code:
        code=code.replace('buildTypes {','buildTypes {\n        debug { applicationIdSuffix ".preview" }',1)
        gradle.write_text(code)
    code=gradle.read_text()
    import re
    count=int(os.environ.get('GLOW_PREVIEW_VERSION','5'))
    code=re.sub(r'debug \{ (?:versionNameSuffix "-preview\.\d+"; )?applicationIdSuffix "\.preview" \}', f'debug {{ versionNameSuffix "-preview.{count}"; applicationIdSuffix ".preview" }}',code)
    code=re.sub(r'versionCode \d+',f'versionCode {count}',code)
    gradle.write_text(code)
