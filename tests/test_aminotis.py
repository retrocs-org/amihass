"""Optional AmiNotis delivery policy; fake local transport, no Home Assistant."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
program=r'''#define AN_HOST
#define AH_NOTIS_TEST
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "aminotis.h"
struct MsgPort {int mp_SigBit;};
struct ANClient {struct MsgPort *reply;void *pending;};
static struct MsgPort port={3};static int present=1,hold,reject,result=AN_OK,caps=AN_CAP_HISTORY,posts,statuses,closed;
static struct ANRequest sent;static struct ANEvent delivered[32];
static void Forbid(void){} static void Permit(void){} static void *FindPort(const char *s){(void)s;return present?&port:NULL;}
static void an_close(struct ANClient *c){++closed;c->pending=NULL;c->reply=NULL;}
static void an_request(struct ANRequest *r,enum ANOperation op){memset(r,0,sizeof(*r));r->operation=op;}
static int an_submit(struct ANClient *c,const struct ANRequest *r){assert(!c->pending);if(reject)return AN_BUSY;c->pending=&port;c->reply=&port;sent=*r;return AN_OK;}
static int an_receive(struct ANClient *c,struct ANResponse *r){if(hold)return 0;memset(r,0,sizeof(*r));r->result=result;r->status.capabilities=caps;if(sent.operation==AN_POST)delivered[posts++]=sent.event;else ++statuses;c->pending=NULL;return 1;}
#include "MODULE"
static void tick(int state,const struct AHNote *notes,int count,unsigned long now){ah_notis_step(1,state,"https://private.fixture.invalid",notes,count,now);}
static void flush(int state,const struct AHNote *notes,int count,unsigned long now){int i;for(i=0;i<12;++i)tick(state,notes,count,now);}
int main(void){struct AHNote note;int old;memset(&note,0,sizeof(note));strcpy(note.id,"fixture");strcpy(note.title,"Alarm\nnotice");strcpy(note.message,"Local fixture only");strcpy(note.created,"date1");
 ah_notis_step(0,1,"secret",NULL,0,1);assert(!posts&&!statuses&&!client.pending);flush(1,NULL,0,10);assert(posts==1&&!strcmp(delivered[0].app,"AmiHASS")&&!strstr(delivered[0].body,"private.fixture")&&delivered[0].severity==AN_INFO);flush(1,NULL,0,11);assert(posts==1);
 flush(2,NULL,0,12);assert(posts==2&&delivered[1].severity==AN_WARNING);flush(2,NULL,0,13);assert(posts==2);flush(3,NULL,0,14);assert(posts==3&&delivered[2].severity==AN_ERROR);flush(1,&note,1,15);assert(posts==5&&!strcmp(delivered[4].title,"Alarm notice"));flush(1,&note,1,16);assert(posts==5);strcpy(note.message,"Changed");flush(1,&note,1,17);assert(posts==6);tick(1,NULL,0,18);flush(1,&note,1,19);assert(posts==6); /* replay suppressed */
 ah_notis_close();old=posts;present=0;flush(1,&note,1,20);assert(posts==old&&!queued);present=1;flush(1,&note,1,21);assert(posts==old); /* no old alert backlog */
 ah_notis_close();hold=1;tick(1,NULL,0,30);assert(client.pending&&ah_notis_signals());tick(1,NULL,0,33);assert(!client.pending&&!queued);hold=0;old=posts;flush(1,NULL,0,34);assert(posts==old);
 ah_notis_close();caps=0;flush(1,NULL,0,40);assert(!queued&&!client.pending);caps=AN_CAP_HISTORY;ah_notis_close();reject=1;tick(1,NULL,0,50);assert(!queued&&!client.pending);reject=0;
 ah_notis_close();tick(1,&note,1,60);ah_notis_step(1,5,"sample://amihass",NULL,0,60);assert(!queued&&!client.pending);flush(5,&note,1,61);assert(!queued&&!client.pending);ah_notis_step(0,1,"",NULL,0,62);assert(!client.reply);
 /* A newer connection event queued while the old post is in flight survives. */
 tick(1,NULL,0,70);tick(1,NULL,0,70);assert(client.pending&&sent.operation==AN_POST);hold=1;tick(2,NULL,0,70);assert(queued==2);hold=0;flush(2,NULL,0,70);assert(delivered[posts-1].severity==AN_WARNING);
 ah_notis_close();puts("AmiNotis: opt-in, connection transitions, HA updates/replay suppression, source isolation, sanitization, absent/busy/incompatible/timeout and in-flight updates passed.");return 0;}
'''
program=program.replace('MODULE',str(root/'src/aminotis_bridge.c'))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99','-Wno-deprecated-declarations','-I'+str(root/'include'),'-I'+str(root/'SDK'),'-I'+str(root/'src/aminotis_sdk'),str(p/'test.c'),'-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],check=True)
