"""Execute the production home-switch controller with local files and fake UI."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1];s=(root/'src/dashboard.c').read_text();a=s.index('static int home_has_tiles(');b=s.index('int main(',a)
program=r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include "dashboard_homes.h"
#include "dashboard_extras.h"
#include "nd_panel.h"
#define MEMF_PUBLIC 1
#define MEMF_CLEAR 2
typedef long BPTR;
struct Dash {int auto_homes,home_loaded,in_controls,dirty,ready,selected,round,queued,force,editing;char wanted_home[64],defer_home[64],server[160],status[160];struct AHDashboardBook book,*undo;struct AHDashboardLayout layout;struct AmiHASSEntity values[24];time_t received[24];int results[24];struct AHControls controls[24];unsigned long camera_attempt[24],status_due;unsigned int row_offset;int sparks;};
static struct AHPageProfiles page_profiles;static int auto_target,auto_pending,consent,fresh=1,fail_save,event_at;struct NDPanel{int unused;};static struct NDPanel panel;
static void *AllocVec(size_t n,int flags){(void)flags;return calloc(1,n);}static void FreeVec(void *p){free(p);}static BPTR CreateDir(const char *path){mkdir(path,0700);return 1;}static void UnLock(BPTR b){(void)b;}
static void update(struct Dash *d){(void)d;}static void pause_client(struct Dash *d){d->queued=d->force=-1;}static void ui_close(struct Dash *d){(void)d;}static int ui_open(struct Dash *d){(void)d;return 1;}static void ah_sparks_reset(void *s){(void)s;}static int room_source_current(const char *source){assert(strstr(source,"https://")||!strcmp(source,"sample://amihass"));return fresh;}
static int save_layout(struct Dash *d){if(fail_save)return 0;d->book.pages[d->book.current]=d->layout;if(!ah_home_save(&d->book,&page_profiles,AH_HOMES_DIR))return 0;d->dirty=0;return 1;}
struct NDPanel *nd_panel_open(const char *title,const struct NDPanelField *f,unsigned int n,const char **buttons,unsigned int count){(void)f;assert(strstr(title,"home changed")&&n==1&&count==3&&!strcmp(buttons[2],"Stay"));return &panel;}void nd_panel_close(struct NDPanel *p){(void)p;}int nd_panel_event(struct NDPanel *p){(void)p;return fail_save&&event_at++?102:consent;}void nd_panel_title(struct NDPanel *p,const char *t){(void)p;assert(strstr(t,"Could not save"));}void nd_panel_wait(struct NDPanel *p,unsigned long a,unsigned long b){(void)p;(void)a;(void)b;}
'''+s[a:b]+r'''
static void setup(struct Dash *d,const struct AHSettingsBackup *a,const char *key,const char *server){memset(d,0,sizeof(*d));d->auto_homes=d->home_loaded=1;d->book=a->book;d->layout=d->book.pages[d->book.current];page_profiles=a->profiles;strcpy(d->wanted_home,key);strcpy(d->server,server);event_at=0;}
int main(void){struct Dash *d=calloc(1,sizeof(*d));struct AHSettingsBackup *a=calloc(1,sizeof(*a)),*b=calloc(1,sizeof(*b)),*check=calloc(1,sizeof(*check));char ka[64],kb[64],path[300];FILE *f;assert(d&&a&&b&&check);mkdir("ENVARC:AmiHASS",0700);mkdir(AH_HOMES_DIR,0700);ah_source_key("https://a.invalid",ka);ah_source_key("https://b.invalid",kb);ah_dashboard_book_defaults(&a->book);strcpy(a->book.source,ka);strcpy(a->book.source_name,"Home A");strcpy(a->book.pages[0].tiles[0].entity,"light.same_id");strcpy(a->book.pages[0].tiles[0].label,"A tile");b->book=a->book;strcpy(b->book.source,kb);strcpy(b->book.source_name,"Home B");strcpy(b->book.pages[0].tiles[0].label,"B tile");assert(ah_home_save(&a->book,&a->profiles,AH_HOMES_DIR)&&ah_home_save(&b->book,&b->profiles,AH_HOMES_DIR));
 setup(d,a,kb,"https://b.invalid");home_follow(d);assert(!strcmp(d->book.source,kb)&&!strcmp(d->layout.tiles[0].label,"B tile")&&!d->ready);
 setup(d,a,kb,"https://b.invalid");d->dirty=1;strcpy(d->layout.tiles[0].label,"Draft");consent=102;home_follow(d);assert(d->dirty&&!strcmp(d->layout.tiles[0].label,"Draft")&&!strcmp(d->defer_home,kb));
 setup(d,a,kb,"https://b.invalid");d->dirty=1;consent=101;home_follow(d);assert(!d->dirty&&!strcmp(d->book.source,kb));assert(ah_home_load(check,AH_HOMES_DIR,ka)==1&&!strcmp(check->book.pages[0].tiles[0].label,"A tile"));
 setup(d,a,kb,"https://b.invalid");d->dirty=1;strcpy(d->layout.tiles[0].label,"Saved draft");consent=100;home_follow(d);assert(!strcmp(d->book.source,kb));assert(ah_home_load(check,AH_HOMES_DIR,ka)==1&&!strcmp(check->book.pages[0].tiles[0].label,"Saved draft"));
 setup(d,a,ka,"https://a.invalid");d->dirty=1;strcpy(d->layout.tiles[0].label,"Recovered draft");home_follow(d);assert(!strcmp(d->layout.tiles[0].label,"Recovered draft"));
 setup(d,a,kb,"https://b.invalid");d->dirty=1;fail_save=1;home_follow(d);assert(d->dirty&&!strcmp(d->book.source,ka));fail_save=0;
 setup(d,a,kb,"https://b.invalid");fresh=0;home_follow(d);assert(!strcmp(d->book.source,ka));fresh=1;
 setup(d,a,kb,"https://a.invalid");home_follow(d);assert(!strcmp(d->book.source,ka));
 assert(ah_home_path(AH_HOMES_DIR,kb,path,sizeof(path)));f=fopen(path,"wb");fputs("bad",f);fclose(f);setup(d,a,kb,"https://b.invalid");home_follow(d);assert(!strcmp(d->book.source,ka)&&strstr(d->status,"unreadable"));
 setup(d,a,ka,"https://a.invalid");d->book.source[0]=0;home_follow(d);assert(!d->book.source[0]&&strstr(d->status,"Bind"));free(a);free(b);free(check);free(d);puts("Home switching: isolated saved layouts, same-ID separation, Save/Discard/Stay, failed Save, recovered drafts, stale source and corrupt snapshots passed.");return 0;}
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99','-Wno-deprecated-declarations','-I'+str(root/'include'),'-I'+str(root/'SDK'),str(p/'test.c')]+[str(root/'src'/f) for f in ('core.c','dashboard_layout.c','dashboard_profile.c','settings_backup.c','dashboard_homes.c')]+['-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],cwd=p,check=True)
