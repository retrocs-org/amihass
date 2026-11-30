/* Disposable local AmiNotis sink: no Home Assistant or device requests. */
#include <proto/exec.h>
#include <exec/memory.h>
#include <stdio.h>
#include <string.h>
#include "aminotis_bridge.h"
#include "../src/aminotis_sdk/aminotis_wire.h"
long __stack=32768;
static struct MsgPort *sink;static int posts,statuses,errors;
static void pump(void)
{struct ANMessage *m;while((m=(struct ANMessage*)GetMsg(sink))!=NULL){Forbid();if(m->magic!=AN_MAGIC||m->version!=AN_VERSION||m->message.mn_Length!=sizeof(*m))++errors;memset(&m->response,0,sizeof(m->response));m->response.result=AN_OK;m->response.status.capabilities=AN_CAP_HISTORY;if(m->request.operation==AN_STATUS)++statuses;else if(m->request.operation==AN_POST){++posts;if(strcmp(m->request.event.app,"AmiHASS")||strstr(m->request.event.body,"private.fixture"))++errors;}else ++errors;m->phase=AN_REPLIED;ReplyMsg(&m->message);Permit();}}
static void run(int state,const struct AHNote *note,int count,unsigned long now)
{int i;for(i=0;i<16;++i){ah_notis_step(1,state,"https://private.fixture.invalid",note,count,now);pump();}}
int main(void)
{struct AHNote note;int ok=0,before;sink=CreateMsgPort();if(!sink)return 10;Forbid();if(FindPort(AN_PORT)){Permit();DeleteMsgPort(sink);return 10;}sink->mp_Node.ln_Name=AN_PORT;AddPort(sink);Permit();memset(&note,0,sizeof(note));strcpy(note.id,"sample-notice");strcpy(note.title,"Local sample alert");strcpy(note.message,"No real device action.");run(1,NULL,0,10);if(posts!=1||statuses!=1)goto done;run(2,NULL,0,11);if(posts!=2)goto done;run(3,NULL,0,12);if(posts!=3)goto done;run(1,&note,1,13);if(posts!=5)goto done;run(1,&note,1,14);if(posts!=5)goto done;strcpy(note.message,"Updated local sample alert");run(1,&note,1,15);if(posts!=6)goto done;ah_notis_close();before=posts;ah_notis_step(1,1,"https://fixture.invalid",NULL,0,20);ah_notis_step(1,1,"https://fixture.invalid",NULL,0,24);if(GetMsg(sink)||ah_notis_signals())goto done;ah_notis_close();Forbid();RemPort(sink);Permit();run(1,&note,1,30);if(posts!=before||ah_notis_signals())goto removed;ok=!errors;
removed:ah_notis_close();DeleteMsgPort(sink);if(ok)puts("PASS: native AmiNotis protocol handshake, connection alerts, persistent updates, deduplication, timeout cleanup and absent service; local fixtures only.");return ok?0:10;
done:ah_notis_close();Forbid();RemPort(sink);Permit();goto removed;}
