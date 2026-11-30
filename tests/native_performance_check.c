/* Repeatable, sample-only SDK performance probe. Never sends ACTION messages. */
#include <exec/types.h>
#include <exec/memory.h>
#include <dos/dos.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <stdio.h>
#include <string.h>
#include "amihass.h"
#include "amihass_config.h"
#include "camera.h"
long __stack=65536;
static unsigned long minimum=~0UL;
static unsigned long ticks(void)
{struct DateStamp d;DateStamp(&d);return (unsigned long)d.ds_Days*86400UL*TICKS_PER_SECOND+(unsigned long)d.ds_Minute*60UL*TICKS_PER_SECOND+d.ds_Tick;}
static unsigned long sample(void){unsigned long n=AvailMem(MEMF_FAST);if(n<minimum)minimum=n;return n;}
static struct AmiHASSMessage *answer(struct AmiHASSClient *c)
{unsigned int i;struct AmiHASSMessage *m;for(i=0;i<1000;++i){sample();m=amihass_reply(c);if(m)return m;Delay(1);}return NULL;}
static int query(struct AmiHASSClient *c,int kind,const char *entity,const char *domain)
{struct AmiHASSMessage *m;int ok;if(!amihass_send(c,kind,"QA.Performance",entity,NULL,0,AMIHASS_QUERY_ONCE,domain,NULL))return 0;m=answer(c);if(!m)return 0;ok=m->result==AMIHASS_OK;FreeVec(m);return ok;}
static int snapshot(struct AmiHASSClient *c)
{struct AmiHASSMessage *m;unsigned int i,width,height;unsigned long n,offset=0,size=0;unsigned char image[8192];char version[20]="",format[8];const unsigned char *bytes;
 for(i=0;i<300;++i){if(!amihass_snapshot_size(c,"QA.Performance","camera.amihass_sample_driveway",(long)offset,offset ? version:NULL,i==0,1))return 0;m=answer(c);if(!m)return 0;
  if(m->result==AMIHASS_WAIT||m->result==AMIHASS_BUSY){FreeVec(m);Delay(1);continue;}
  bytes=amihass_snapshot_data(m,&n);if(!bytes||!n||m->total<=0||(unsigned long)m->total>sizeof(image)||(unsigned long)m->offset!=offset){FreeVec(m);return 0;}
  if(!offset){size=m->total;strncpy(version,m->item.updated,sizeof(version)-1);version[sizeof(version)-1]=0;}
  if((unsigned long)m->total!=size||n>size-offset||strcmp(version,m->item.updated)){FreeVec(m);return 0;}
  memcpy(image+offset,bytes,n);offset+=n;FreeVec(m);if(offset==size)return ah_camera_probe(image,size,&width,&height,format)&&width==160&&height==96;
 }return 0;}
static int tracked(struct AmiHASSClient *c,unsigned long *value)
{struct AmiHASSMessage *m;unsigned int i;int found=0;if(!amihass_send(c,AMIHASS_DIAGNOSTICS,"QA.Performance",NULL,NULL,0,0,"overview",NULL))return 0;m=answer(c);if(!m)return 0;if(m->result==AMIHASS_OK)for(i=0;i<(unsigned int)m->count;++i)if(!strcmp(m->items[i].id,"memory.tracked"))found=sscanf(m->items[i].state,"%lu",value)==1;FreeVec(m);return found;}
static int report(struct AmiHASSClient *c,const char *phase,unsigned long before,unsigned long started,unsigned int requests,unsigned long tracked_before)
{unsigned long after=sample(),low=minimum,drop=before>low ? before-low:0,retained=before>after ? before-after:0,elapsed=ticks()-started,tracked_after;
 if(!tracked(c,&tracked_after))return 0;
 printf("PERF %s operations=%u ticks=%lu ticks_per_second=%d fast_before=%lu fast_min=%lu fast_after=%lu observed_peak=%lu retained=%lu tracked_before=%lu tracked_after=%lu\n",phase,requests,elapsed,TICKS_PER_SECOND,before,low,after,drop,retained,tracked_before,tracked_after);
 return tracked_after<=tracked_before+65536UL;}
int main(void)
{struct AmiHASSConfig cfg;struct AmiHASSClient c;struct AmiHASSMessage *m=NULL;unsigned long before,started,tracked_before,idle_before=0,idle_after=0;unsigned int i;const char *phase="startup";int ok=0;setvbuf(stdout,NULL,_IONBF,0);memset(&c,0,sizeof(c));amihass_config_defaults(&cfg);cfg.sample_mode=1;cfg.boot=0;cfg.low_memory=1;strcpy(cfg.service_dir,"QATests:");
 if(!amihass_config_save(&cfg)||!amihass_start("QATests:AmiHASSService"))goto done;
 for(i=0;i<300;++i){int exists;Forbid();exists=FindPort(AMIHASS_PORT)!=NULL;Permit();if(exists)break;Delay(2);}if(i==300)goto done;
 if(!query(&c,AMIHASS_QUERY,"light.amihass_sample_living_room",NULL))goto done;
 puts("QA: sample-only Workbench warm-up (20 seconds)");Delay(20*TICKS_PER_SECOND); /* Let Workbench startup services settle. */
 if(!tracked(&c,&tracked_before))goto done;phase="discovery";before=sample();minimum=before;started=ticks();for(i=0;i<100;++i)if(!query(&c,AMIHASS_DEVICES,NULL,NULL))goto done;if(!report(&c,"discovery",before,started,100,tracked_before))goto done;
 if(!tracked(&c,&tracked_before))goto done;phase="cached_queries";before=sample();minimum=before;started=ticks();for(i=0;i<250;++i)if(!query(&c,AMIHASS_QUERY,"light.amihass_sample_living_room",NULL))goto done;if(!report(&c,"cached_queries",before,started,250,tracked_before))goto done;
 phase="camera";if(!snapshot(&c))goto done;if(!tracked(&c,&tracked_before))goto done;before=sample();minimum=before;started=ticks();for(i=0;i<20;++i)if(!snapshot(&c))goto done;if(!report(&c,"camera",before,started,20,tracked_before))goto done;if(before>sample()&&before-sample()>65536UL)goto done;
 phase="idle";for(i=0;i<2;++i){unsigned int j;int found=0;if(!amihass_send(&c,AMIHASS_DIAGNOSTICS,"QA.Performance",NULL,NULL,0,0,"cost",NULL))goto done;m=answer(&c);if(!m||m->result!=AMIHASS_OK)goto done;for(j=0;j<(unsigned int)m->count;++j)if(!strcmp(m->items[j].id,"http.request_bytes")){unsigned long n=0;found=sscanf(m->items[j].state,"%lu",&n)==1;if(i)idle_after=n;else idle_before=n;}FreeVec(m);m=NULL;if(!found)goto done;if(!i){if(!tracked(&c,&tracked_before))goto done;before=sample();minimum=before;started=ticks();Delay(7*TICKS_PER_SECOND);if(!report(&c,"idle",before,started,0,tracked_before))goto done;}}
 if(idle_before!=idle_after||idle_after)goto done;
 puts("PASS: sample-only discovery, cached query, camera and idle measurements; no HTTP or device controls.");ok=1;
done:if(!ok)printf("FAIL: sample performance phase %s\n",phase);if(m)FreeVec(m);amihass_client_close(&c);if(amihass_send(&c,AMIHASS_STOP,"QA.Performance",NULL,NULL,0,0,NULL,NULL)){m=answer(&c);if(m)FreeVec(m);}amihass_client_close(&c);return ok ? 0:10;}
