"""Drive the actual paged preview without allowing file writes or actions."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'src/dashboard.c').read_text();a=s.index('static int settings_preview(');b=s.index('static int backup_confirm(',a)
program=r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "dashboard_homes.h"
#include "nd_panel.h"
struct NDPanel {int unused;};static struct NDPanel panel;static int mode,event_at,choice_at;static unsigned int choice;static char seen[12000];
static const int events[]={102,101,4,102,4,102,4,4,103};
struct NDPanel *nd_panel_open(const char *title,const struct NDPanelField *f,unsigned int n,const char **buttons,unsigned int count){assert(strstr(title,"preview")&&n==8&&count==4&&!strcmp(buttons[0],"Restore"));assert(!strcmp(f[0].value,"Home B")&&!strcmp(f[1].value,"READ ONLY")&&strstr(f[2].value,"Different home"));seen[0]=0;return &panel;}
void nd_panel_close(struct NDPanel *p){assert(p==&panel);}void nd_panel_choices(struct NDPanel *p,unsigned int i,const char **labels,unsigned int active){(void)p;assert(i==3&&labels[0]);choice=active;}unsigned int nd_panel_choice(struct NDPanel *p,unsigned int i){(void)p;assert(i==3);return choice;}
void nd_panel_set(struct NDPanel *p,unsigned int i,const char *text){(void)p;assert(i>=5&&i<8);assert(strlen(seen)+strlen(text)+2<sizeof(seen));strcat(seen,text);strcat(seen,"|");}void nd_panel_enable(struct NDPanel *p,unsigned int id,int enabled){(void)p;(void)enabled;assert(id==101||id==102);}void nd_panel_wait(struct NDPanel *p,unsigned long signal,unsigned long ticks){(void)p;(void)signal;(void)ticks;}
int nd_panel_event(struct NDPanel *p){int e;(void)p;if(mode==0)return 103;if(mode==1)return 100;assert(event_at<9);e=events[event_at++];if(e==4)choice=++choice_at;return e;}
'''+s[a:b]+r'''
int main(void){struct AHSettingsBackup *a=calloc(1,sizeof(*a)),*before=calloc(1,sizeof(*before));char current[64];unsigned int i;assert(a&&before);ah_dashboard_book_defaults(&a->book);strcpy(a->book.source_name,"Home B");ah_source_key("https://b.invalid",a->book.source);ah_source_key("https://a.invalid",current);a->book.read_only=1;for(i=1;i<5;++i){char name[33];sprintf(name,"Page%u",i+1);assert(ah_dashboard_page_add(&a->book,name));}a->favourites.count=a->profiles.count=4;a->camera_interval=300;for(i=0;i<4;++i){sprintf(a->favourites.items[i].name,"Favourite%u",i+1);sprintf(a->favourites.items[i].id,"light.fixture_%u",i);strcpy(a->favourites.items[i].source,a->book.source);sprintf(a->profiles.pages[i].name,"Schedule%u",i+1);a->profiles.pages[i].from=18;a->profiles.pages[i].until=23;a->profiles.pages[i].profile=1;}*before=*a;for(mode=0;mode<3;++mode){event_at=choice_at=0;assert(settings_preview(&a->book,a,current,0)==(mode==1));assert(!memcmp(a,before,sizeof(*a)));if(mode==2)assert(strstr(seen,"Page5")&&strstr(seen,"Favourite4")&&strstr(seen,"Schedule4")&&strstr(seen,"Camera refresh: 300")&&strstr(seen,"#ffc080"));}free(a);free(before);puts("Backup preview: home/access visibility, complete paged pages/favourites/schedules/presets, refresh details and cancellation without mutation passed.");return 0;}
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99','-Wno-deprecated-declarations','-I'+str(root/'include'),'-I'+str(root/'SDK'),str(p/'test.c'),str(root/'src/core.c'),str(root/'src/dashboard_layout.c'),str(root/'src/dashboard_profile.c'),'-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],check=True)
