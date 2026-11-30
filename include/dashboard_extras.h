#ifndef AH_DASHBOARD_EXTRAS_H
#define AH_DASHBOARD_EXTRAS_H
#include <stdio.h>
#include <string.h>
#include "dashboard.h"
#include "dashboard_source.h"
#include "recovery_io.h"
#define AH_CAMERA_POLICY_FILE "ENVARC:AmiHASS/CameraRefresh.cfg"
static int ah_dashboard_bound(const struct AHDashboardBook *b,const char *source,int sample)
{return (!b->source[0]&&sample)||ah_source_matches(b->source,source);}
static int ah_camera_interval_valid(unsigned int n){return !n||n==60||n==300||n==900;}
static unsigned int ah_camera_policy_load(const char *path)
{FILE *f;unsigned int n=0;char header[32],line[32],extra;f=fopen(path,"rb");if(!f)return 0;if(!fgets(header,sizeof(header),f)||strcmp(header,"AMIHASSCAMERA1\n")||!fgets(line,sizeof(line),f)||sscanf(line,"%u %c",&n,&extra)!=1||fgetc(f)!=EOF||!ah_camera_interval_valid(n))n=0;fclose(f);return n;}
static int ah_camera_policy_save(const char *path,unsigned int n)
{FILE *f;char fresh[300],old[300];int ok,existed=0;if(!ah_camera_interval_valid(n)||strlen(path)>290)return 0;sprintf(fresh,"%s.new",path);sprintf(old,"%s.old",path);f=fopen(fresh,"wb");if(!f)return 0;ok=fprintf(f,"AMIHASSCAMERA1\n%u\n",n)>0;if(fclose(f))ok=0;if(!ok){remove(fresh);return 0;}f=fopen(path,"rb");if(f){fclose(f);if(remove(old)&&!ah_file_missing(old)){remove(fresh);return 0;}if(rename(path,old)){remove(fresh);return 0;}existed=1;}else if(!ah_file_missing(path)){remove(fresh);return 0;}if(rename(fresh,path)){if(existed)rename(old,path);remove(fresh);return 0;}remove(old);return 1;}
/* Tile override: 0 follows the global policy, 1 means manual only. */
static unsigned int ah_camera_tile_interval(unsigned int tile,unsigned int global)
{return tile==1 ? 0:tile ? (ah_camera_interval_valid(tile) ? tile:0):global;}
/* Keep all existing tiles, including entities absent from a bounded discovery
 * page. A missing entity may simply be on the next server page. Never infer
 * deletion from a partial catalogue. New entries have no actions. */
static int ah_dashboard_room_merge(struct AHDashboardLayout *out,const struct AHDashboardLayout *current,const struct AHDashboardLayout *room,unsigned int *added,unsigned int *retained)
{struct AHDashboardLayout draft;unsigned int i,j,k,used,highest=0,n=0,kept=0;draft=*current;
 if(!draft.columns||draft.columns>4||!draft.rows||draft.rows>6)return 0;
 for(i=0;i<AH_DASH_TILES;++i)if(draft.tiles[i].entity[0]||draft.tiles[i].label[0]){highest=i+1;if(draft.tiles[i].entity[0])++kept;}
 for(i=0;i<ah_dashboard_count(room);++i){if(!room->tiles[i].entity[0])continue;
  for(j=0;j<AH_DASH_TILES;++j)if(!strcmp(draft.tiles[j].entity,room->tiles[i].entity))break;if(j<AH_DASH_TILES)continue;
  used=draft.columns*6;draft.rows=6;for(k=0;k<used;++k)if(!draft.tiles[k].entity[0]&&!draft.tiles[k].label[0]&&ah_dashboard_anchor(&draft,k)==(int)k)break;if(k==used)return 0;
  draft.tiles[k]=room->tiles[i];draft.tiles[k].action[0]=0;if(k+1>highest)highest=k+1;++n;
 }
 draft.rows=current->rows;if(highest>ah_dashboard_count(&draft))draft.rows=(highest+draft.columns-1)/draft.columns;
 *out=draft;*added=n;*retained=kept;return 1;}
/* Raw Amiga key codes. Selection never dispatches a device action. */
static int ah_dashboard_key_select(const struct AHDashboardLayout *l,int selected,unsigned int key,int reverse)
{int count=(int)ah_dashboard_count(l),next=selected,tries;if(!count||selected<0||selected>=count)return selected;
 if(key==0x42){for(tries=0;tries<count;++tries){next=(next+(reverse?count-1:1))%count;if(ah_dashboard_anchor(l,next)==next)break;}}
 else if(key==0x4f&&selected%(int)l->columns)next=selected-1;
 else if(key==0x4e&&selected%(int)l->columns+(int)ah_dashboard_span_columns(&l->tiles[selected])<(int)l->columns)next=selected+ah_dashboard_span_columns(&l->tiles[selected]);
 else if(key==0x4c&&selected>=(int)l->columns)next=selected-l->columns;
 else if(key==0x4d&&selected+(int)(l->columns*ah_dashboard_span_rows(&l->tiles[selected]))<count)next=selected+l->columns*ah_dashboard_span_rows(&l->tiles[selected]);
 return ah_dashboard_anchor(l,next);}

/* Keep a selected tall tile visible without snapping a clipped viewport back. */
static unsigned int ah_dashboard_scroll_for(const struct AHDashboardLayout *l,unsigned int selected,unsigned int first,unsigned int rows)
{unsigned int row,span,last;if(!rows||rows>l->rows||selected>=ah_dashboard_count(l))return 0;last=l->rows-rows;if(first>last)first=last;row=selected/l->columns;span=ah_dashboard_span_rows(&l->tiles[selected]);if(row+span<=first)first=row;else if(row>=first+rows)first=span>rows?row:row+span-rows;return first>last?last:first;}
static int ah_camera_auto_due(unsigned int interval,unsigned long now,unsigned long last,int connected,int visible,int active,int busy)
{return interval&&ah_camera_interval_valid(interval)&&now&&connected&&visible&&active&&!busy&&(!last||(now>=last&&now-last>=interval));}
/* Last values remain visible, but never look current while offline/unavailable. */
static const char *ah_dashboard_availability(int result,int connected,int received,int available,unsigned long age,unsigned int refresh)
{if(!connected)return "Offline";if(result==8||!available)return "Unavailable";if(received&&(result!=1||ah_dashboard_stale(age,refresh)))return "Cached";if(!received)return result==2 ? "Updating":"No value";return "Available";}
static void ah_room_label(char out[33],const char *in){unsigned int i;for(i=0;i<32&&in[i];++i)out[i]=(unsigned char)in[i]<32||in[i]==127 ? ' ':in[i];out[i]=0;}
static unsigned int ah_dashboard_room_layout(struct AHDashboardLayout *out,const char *name,const struct AmiHASSEntity *items,unsigned int count)
{unsigned int i,j,n=0;ah_dashboard_defaults(out);memset(out->tiles,0,sizeof(out->tiles));ah_room_label(out->name,name[0] ? name:"Room");for(i=0;i<count&&n<AH_DASH_TILES;++i){if(!amihass_entity_id(items[i].id))continue;for(j=0;j<n;++j)if(!strcmp(out->tiles[j].entity,items[i].id))break;if(j<n)continue;strcpy(out->tiles[n].entity,items[i].id);ah_room_label(out->tiles[n].label,items[i].name[0] ? items[i].name:items[i].id);++n;}out->columns=n>12 ? 4:2;out->rows=n ? (n+out->columns-1)/out->columns:1;return n;}
#endif
