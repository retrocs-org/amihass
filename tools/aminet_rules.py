"""Mechanical Aminet upload/readme rules; see docs/AMINET.md for content review."""
from datetime import datetime,timezone
import re,shutil,subprocess
from release_support import ReleaseError

def require(ok,message):
    if not ok:raise ReleaseError('Aminet: '+message)

def validate_short(text):
    require(bool(text) and len(text)<=40 and not any(ord(c)<32 or ord(c)>126 for c in text),'Short must be 1-40 printable characters')
    require(not re.search(r'\b(?:AmiHASS|Amiga|AmigaOS|m68k|ppc|MorphOS|AROS)\b|\b\d+(?:\.\d+)+\b',text,re.I),'Short must describe function, without project name, version or platform')
    return text

def validate_readme(data,version=None,uploader=None):
    try:text=data.decode('ascii')
    except UnicodeDecodeError:raise ReleaseError('Aminet: readme must be plain ASCII') from None
    require(text.endswith('\n') and '\r' not in text,'readme needs LF-only lines and a final LF')
    require(all(len(line)<=78 and not any(ord(c)<32 for c in line) for line in text.splitlines()),'readme lines must be printable and at most 78 characters')
    require('\n\n' in text,'header must be followed by a blank line and description')
    header,body=text.split('\n\n',1);fields={}
    require(header.startswith('Short:'),'Short must be the first field')
    for line in header.splitlines():
        match=re.fullmatch(r'([A-Za-z]+):[ ]*(.+)',line)
        require(match is not None,'invalid header line')
        key,value=match.groups();require(key not in fields,'duplicate header field');fields[key]=value.strip()
    require(all(fields.get(k) for k in ('Short','Uploader','Type','Architecture')),'missing required field')
    validate_short(fields['Short'])
    if fields.get('Kurz'):validate_short(fields['Kurz'])
    if fields.get('Replaces'):
        require(all(re.fullmatch(r'[a-z][a-z0-9-]*/[a-z][a-z0-9-]*/[A-Za-z0-9_.?*+-]+',v.strip()) for v in fields['Replaces'].split(';')),'Replaces requires full Aminet package paths')
    require(bool(re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+',fields['Uploader'])),'Uploader must be a readable email')
    require(fields['Type']=='util/wb','AmiHASS belongs in util/wb')
    require(fields['Architecture']=='m68k-amigaos >= 3.0.0','AmiHASS architecture must match its compiled target')
    require(fields.get('Distribution') in ('Aminet','NoCD'),'invalid Distribution')
    require(bool(re.fullmatch(r'\d+(?:\.\d+)+',fields.get('Version',''))),'missing or invalid Version')
    if version is not None:require(fields['Version']==version,'readme version differs from release')
    if uploader is not None:require(fields['Uploader']==uploader,'readme uploader differs from FTP contact')
    require(bool(body.strip()),'missing package description')
    return fields

def validate_files(names):
    require(set(names)=={'AmiHASS.lha','AmiHASS.readme'},'use the stable matching AmiHASS.lha / AmiHASS.readme pair')
    for name in names:require(len(name)<=30 and bool(re.fullmatch(r'[A-Za-z0-9_.-]+',name)),'invalid filename or more than 30 characters')

def validate_history(version,history,now=None):
    now=now or datetime.now(timezone.utc)
    for previous,date in history:
        require(date.tzinfo is not None,"upload history needs timezone-aware dates")
        require(previous!=version,'use a new version for an update; never resubmit the same version')
        require((now-date).total_seconds()>=7*86400,'wait at least one week between updates')


def verify_archive(path,tool=None):
    require(path.is_file() and not path.is_symlink(),'archive must be an ordinary file')
    reader=tool or shutil.which('lha')
    require(bool(reader),'install Unix LhA before Aminet submission')
    result=subprocess.run([reader,'t',str(path.resolve())],capture_output=True,timeout=60)
    require(result.returncode==0,'Unix LhA archive integrity test failed')
