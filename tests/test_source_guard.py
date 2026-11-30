"""Exercise source checks in the production service dispatcher with fake I/O."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1];source=(root/'tests/test_backend.py').read_text();scope={'__file__':str(root/'tests/test_backend.py')}
exec(compile(source[:source.index('with tempfile.TemporaryDirectory()')],str(root/'tests/test_backend.py'),'exec'),scope)
main=r'''
static void request(struct Backend *b,struct AmiHASSMessage *m,int kind,const char *key){memset(m,0,sizeof(*m));m->magic=AMIHASS_MAGIC;m->abi=AMIHASS_ABI;m->msg.mn_Length=sizeof(*m);m->msg.mn_ReplyPort=(struct MsgPort*)1;m->kind=kind;strcpy(m->owner,"AmiHASS.Dashboard");strcpy(m->entity,"light.amihass_sample_living_room");strcpy(m->action,"Toggle");if(key)strcpy(m->item.name,key);handle(b,m);}
int main(void){struct Backend *b=calloc(1,sizeof(*b));struct AmiHASSMessage m;int kinds[]={AMIHASS_QUERY,AMIHASS_ACTION,AMIHASS_SUBSCRIBE,AMIHASS_SNAPSHOT,AMIHASS_ATTRIBUTES,AMIHASS_HISTORY,AMIHASS_QUERY_MANY,AMIHASS_SUBSCRIBE_MANY};unsigned int i;char key[64];assert(b);sample_setting=1;reload(b);ah_source_key("https://wrong.invalid",key);for(i=0;i<sizeof(kinds)/sizeof(kinds[0]);++i){request(b,&m,kinds[i],key);assert(m.result==AMIHASS_STALE&&!strcmp(m.item.state,"source_mismatch")&&!b->phase&&!b->queued&&!b->job);}request(b,&m,AMIHASS_QUERY,"sample");assert(m.result==AMIHASS_OK);request(b,&m,AMIHASS_ACTION,"sample");assert(m.result==AMIHASS_WAIT);request(b,&m,AMIHASS_QUERY,"sample");assert(m.result==AMIHASS_OK&&!strcmp(m.item.state,"off"));sample_setting=0;reload(b);request(b,&m,AMIHASS_ACTION,NULL);assert(m.result==AMIHASS_STALE&&!strcmp(m.item.state,"source_mismatch"));request(b,&m,AMIHASS_QUERY,"sample");assert(m.result==AMIHASS_STALE&&!strcmp(m.item.state,"source_mismatch"));free(b);puts("Source guard: reads, batches, snapshots, history and actions reject stale bindings before I/O; sample shared state remains controllable.");return 0;}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'exec').mkdir();(p/'exec/ports.h').write_text('typedef unsigned long ULONG;typedef long LONG;struct MsgPort;struct Message {unsigned short mn_Length;struct MsgPort *mn_ReplyPort;};\n');(p/'test.c').write_text(scope['preamble']+scope['structs']+scope['stubs']+scope['functions']+main)
 cmd=[os.environ.get('CC','cc'),'-std=c99','-Wno-deprecated-declarations','-I'+str(p),'-I'+str(root/'SDK'),'-I'+str(root/'include'),str(p/'test.c')]+[str(root/'src'/f) for f in ('core.c','camera.c','sample.c','browser_data.c')]+['-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],check=True)
