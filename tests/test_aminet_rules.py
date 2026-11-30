"""Aminet's mechanical rules are checked before any FTP connection."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
import sys,tempfile,unittest,json
from unittest.mock import patch
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from aminet_rules import validate_short,validate_readme,validate_files,validate_history,verify_archive
from release_support import ReleaseError
from release import Aminet
BASE=b'Short: Shared Home Assistant connection\nUploader: test@example.org\nType: util/wb\nArchitecture: m68k-amigaos >= 3.0.0\nVersion: 0.4\nDistribution: Aminet\n\nDescription.\n'
class Rules(unittest.TestCase):
 def test_short(self):
  self.assertEqual(validate_short('x'*40),'x'*40)
  for s in ('','x'*41,'AmiHASS bridge','Bridge 0.4','Bridge for AmigaOS','bad\nline'):
   with self.assertRaises(ReleaseError):validate_short(s)
 def test_readme(self):
  self.assertEqual(validate_readme(BASE,'0.4','test@example.org')['Type'],'util/wb')
  for data in (BASE.replace(b'\n',b'\r\n'),BASE+b'x'*79+b'\n',BASE.replace(b'Short:',b'Wrong:'),BASE.replace(b'Type: util/wb\n',b''),BASE.replace(b'Uploader: test@example.org',b'Uploader: test(at)example.org'),BASE.replace(b'Distribution: Aminet',b'Distribution: Everywhere'),BASE.replace(b'Type: util/wb',b'Type: util/unknown'),BASE.replace(b'Architecture: m68k-amigaos >= 3.0.0',b'Architecture: generic'),BASE.replace(b'\n\nDescription.',b'\nType: util/wb\n\nDescription.'),BASE+b'\0',BASE[:-1]):
   with self.assertRaises(ReleaseError):validate_readme(data,'0.4','test@example.org')
  with self.assertRaises(ReleaseError):validate_readme(BASE,'0.5')
  with self.assertRaises(ReleaseError):validate_readme(BASE,uploader='other@example.org')
 def test_names(self):
  validate_files(['AmiHASS.lha','AmiHASS.readme'])
  for names in (['AmiHASS-0.4.lha','AmiHASS-0.4.readme'],['AmiHASS.lha','amihass.readme'],['AmiHASS.lha'],['AmiHASS.lha','AmiHASS.readme','extra.txt'],['bad name.lha','bad name.readme']):
   with self.assertRaises(ReleaseError):validate_files(names)
 def test_history(self):
  now=datetime(2026,11,28,tzinfo=timezone.utc)
  validate_history('0.4',[('0.3',now-timedelta(days=7))],now)
  for history in ([('0.4',now-timedelta(days=30))],[('0.3',now-timedelta(days=6))],[('0.3',now+timedelta(days=1))]):
   with self.assertRaises(ReleaseError):validate_history('0.4',history,now)
 def test_replaces(self):
  validate_readme(BASE.replace(b'\n\n',b'\nReplaces: util/wb/old-AmiHASS*.lha\n\n'))
  with self.assertRaises(ReleaseError):validate_readme(BASE.replace(b'\n\n',b'\nReplaces: ../other/file.lha\n\n'))
 def test_before_network(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'AmiHASS.readme').write_bytes(BASE.replace(b'Short:',b'Wrong:'))
   def no_network(*a,**kw):self.fail('FTP must not open for invalid metadata')
   adapter=Aminet({'aminet':True,'version':'0.4','uploader':'test@example.org','aminet_files':{'AmiHASS.lha':'x','AmiHASS.readme':'y'}},p,p/'receipt.json','hash',no_network)
   with self.assertRaises(ReleaseError):adapter.preflight()
 def test_history_is_checked_before_ftp(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'outputs';old=root/'old/release';old.mkdir(parents=True);new=root/'new/release';new.mkdir(parents=True)
   (new/'AmiHASS.readme').write_bytes(BASE)
   receipt=old/'aminet-receipt.json'
   def no_network(*a,**kw):self.fail('history must be checked before FTP')
   adapter=Aminet({'aminet':True,'version':'0.4','uploader':'test@example.org','aminet_files':{'AmiHASS.lha':'x','AmiHASS.readme':'y'}},new,new/'aminet-receipt.json','hash',no_network)
   for version,days,state in [('0.3',1,'submitted_awaiting_moderation'),('0.4',30,'submitted_awaiting_moderation'),('0.3',30,'in_progress')]:
    receipt.write_text(json.dumps({'version':version,'submitted_at':(datetime.now(timezone.utc)-timedelta(days=days)).isoformat(),'state':state}))
    with self.assertRaises(ReleaseError):adapter.preflight()
 def test_unix_lha_gate(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'AmiHASS.lha';p.write_bytes(b'fixture')
   with patch('aminet_rules.shutil.which',return_value='/fake/lha'),patch('aminet_rules.subprocess.run',return_value=SimpleNamespace(returncode=0)) as run:
    verify_archive(p);self.assertEqual(run.call_args.args[0],['/fake/lha','t',str(p.resolve())])
   with patch('aminet_rules.shutil.which',return_value=None):
    with self.assertRaises(ReleaseError):verify_archive(p)
   with patch('aminet_rules.subprocess.run',return_value=SimpleNamespace(returncode=1)):
    with self.assertRaises(ReleaseError):verify_archive(p,'/fake/lha')
if __name__=='__main__':unittest.main()
