/* Optional bounded asynchronous delivery to AmiNotis. No shell commands. */
#ifndef AH_NOTIS_TEST
#include <proto/exec.h>
#include "aminotis_sdk/aminotis.h"
#endif
#include <string.h>
#include <stdio.h>
#include "aminotis_bridge.h"
#include "dashboard_source.h"
#define NOTIS_QUEUE 4
struct Notice {char event[48],title[81],body[513];unsigned int severity;};
struct Seen {char id[64],digest[64];};
static struct ANClient client;
static struct ANRequest request;
static struct ANResponse response;
static struct Notice queue[NOTIS_QUEUE];
static struct Seen seen[AH_NOTES];
static unsigned int head,queued,replace_seen;
static unsigned long deadline;
static int checking,ready,enabled_before,last_state=-1,was_connected;
static char home[64];
static void clean_text(char *out,unsigned int cap,const char *in)
{unsigned int n=0;if(!in)in="";while(*in&&n+1<cap){unsigned char c=(unsigned char)*in++;if(c=='\n'||c=='\r'||c=='\t')c=' ';if(c>=32&&c!=127)out[n++]=(char)c;}out[n]=0;}
static int available(void)
{int found;Forbid();found=FindPort(AN_PORT)!=NULL;Permit();return found;}
static void discard(void)
{an_close(&client);memset(queue,0,sizeof(queue));head=queued=0;deadline=0;checking=ready=0;}
void ah_notis_close(void)
{discard();memset(seen,0,sizeof(seen));memset(&request,0,sizeof(request));memset(&response,0,sizeof(response));home[0]=0;replace_seen=0;enabled_before=0;last_state=-1;was_connected=0;}
unsigned long ah_notis_signals(void)
{return client.pending&&client.reply?1UL<<client.reply->mp_SigBit:0;}
static void post(const char *event,const char *title,const char *body,unsigned int severity)
{struct Notice *e;unsigned int i;if(!available())return;for(i=client.pending&&!checking?1:0;i<queued;++i){e=&queue[(head+i)%NOTIS_QUEUE];if(!strcmp(e->event,event)){clean_text(e->title,sizeof(e->title),title);clean_text(e->body,sizeof(e->body),body);e->severity=severity;return;}}if(queued==NOTIS_QUEUE)return;e=&queue[(head+queued++)%NOTIS_QUEUE];clean_text(e->event,sizeof(e->event),event);clean_text(e->title,sizeof(e->title),title);clean_text(e->body,sizeof(e->body),body);e->severity=severity;}
static void drain(unsigned long now)
{int result;if(client.pending){if(!an_receive(&client,&response)){if(now>=deadline||deadline-now>3)discard();return;}deadline=0;if(checking){checking=0;ready=response.result==AN_OK&&(response.status.capabilities&AN_CAP_HISTORY)!=0;if(!ready){discard();return;}}else{if(response.result!=AN_OK&&response.result!=AN_REPLACED){discard();return;}if(queued){memset(&queue[head],0,sizeof(queue[head]));head=(head+1)%NOTIS_QUEUE;--queued;}}}
 if(!queued){ready=0;return;}if(!available()){discard();return;}if(!ready){an_request(&request,AN_STATUS);checking=1;}else{struct Notice *e=&queue[head];an_request(&request,AN_POST);strcpy(request.event.app,"AmiHASS");strcpy(request.event.name,"AmiHASS");strcpy(request.event.source,"bridge");strcpy(request.event.group,"AmiHASS");strcpy(request.event.event,e->event);strcpy(request.event.title,e->title);strcpy(request.event.body,e->body);request.event.severity=e->severity;/* AmiNotis rules own popup/sound presentation. */}
 result=an_submit(&client,&request);if(result!=AN_OK){discard();return;}deadline=now+3;}
void ah_notis_step(int enabled,int state,const char *source,const struct AHNote *notes,int count,unsigned long now)
{char key[64],event[48],digest[64],text[430];int i,j;if(!enabled){if(enabled_before||client.reply)ah_notis_close();return;}ah_source_key(source,key);if(!enabled_before||strcmp(home,key)){discard();memset(seen,0,sizeof(seen));replace_seen=0;last_state=-1;was_connected=0;strcpy(home,key);}enabled_before=1;
 if(state!=last_state){if(state==1){post("connection","Home Assistant connected",was_connected?"The connection to Home Assistant has been restored.":"AmiHASS is connected to Home Assistant.",AN_INFO);was_connected=1;}else if(state==3)post("connection","Home Assistant rejected credentials","Check the token in AmiHASS Server Settings. Automatic requests are paused.",AN_ERROR);else if(state==2&&was_connected)post("connection","Home Assistant connection lost","AmiHASS cannot reach Home Assistant. Check Preferences for retry status.",AN_WARNING);last_state=state;}
 if(state==1&&notes){if(count<0)count=0;if(count>AH_NOTES)count=AH_NOTES;for(i=0;i<count;++i){snprintf(text,sizeof(text),"%.63s\n%.255s\n%.39s",notes[i].title,notes[i].message,notes[i].created);ah_source_key(text,digest);for(j=0;j<AH_NOTES;++j)if(!strcmp(seen[j].id,notes[i].id))break;if(j<AH_NOTES&&!strcmp(seen[j].digest,digest))continue;if(j==AH_NOTES){j=(int)replace_seen;replace_seen=(replace_seen+1)%AH_NOTES;}clean_text(seen[j].id,sizeof(seen[j].id),notes[i].id);strcpy(seen[j].digest,digest);snprintf(text,sizeof(text),"%.50s/%.63s",home,notes[i].id);ah_source_key(text,key);snprintf(event,sizeof(event),"ha-%.40s",key+2);post(event,notes[i].title[0]?notes[i].title:"Home Assistant notification",notes[i].message,AN_INFO);}}
 drain(now);}
