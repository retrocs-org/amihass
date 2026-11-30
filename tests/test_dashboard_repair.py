"""Replacement is transactional, preserves presentation, and never sends actions."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'src/dashboard.c').read_text();a=s.index('static int replace_tile_draft(');b=s.index('static int gauge_range(',a)
program=r'''
#include <assert.h>
#include <string.h>
#include <stdio.h>
#include "dashboard_extras.h"
struct Dash {struct AHDashboardBook book;int ready,sample;char server[160],status[160];};
static int consent,fresh,known;static struct AHControls caps;
static int editor_capabilities(const char *id,struct AHControls *out){(void)id;*out=caps;return known;}
static int repair_confirmation(const struct AHDashboardTile *old,const struct AHDashboardTile *next,int selftest){assert(strstr(old->entity,"old")&&next->entity[0]&&!selftest);return consent;}
static int room_source_current(const char *s){assert(!strcmp(s,"sample://amihass"));return fresh;}
'''+s[a:b]+r'''
int main(void){struct Dash d;struct AHDashboardTile t,before;struct AmiHASSEntity chosen;struct AHControls c;int verified;memset(&d,0,sizeof(d));memset(&t,0,sizeof(t));memset(&chosen,0,sizeof(chosen));memset(&c,0,sizeof(c));d.ready=d.sample=1;strcpy(d.server,"sample://amihass");strcpy(t.entity,"light.amihass_sample_old");strcpy(t.label,"My custom label");strcpy(t.action,"Toggle");t.refresh=300;t.display=4;t.timestamp=1;t.camera_refresh=900;t.span_columns=t.span_rows=2;t.gauge_min=-100;t.gauge_max=9999;before=t;strcpy(chosen.id,"light.amihass_sample_new");known=1;fresh=1;
 consent=0;assert(!replace_tile_draft(&d,&t,&chosen,&c,&verified)&&!memcmp(&t,&before,sizeof(t)));consent=1;fresh=0;assert(!replace_tile_draft(&d,&t,&chosen,&c,&verified)&&!memcmp(&t,&before,sizeof(t)));fresh=1;d.ready=0;assert(!replace_tile_draft(&d,&t,&chosen,&c,&verified));d.ready=1;strcpy(d.book.source,"h:0123456789abcdef0123456789abcdef0123456789abcdef");assert(!replace_tile_draft(&d,&t,&chosen,&c,&verified));d.book.source[0]=0;assert(replace_tile_draft(&d,&t,&chosen,&c,&verified));strcpy(before.entity,chosen.id);assert(!memcmp(&t,&before,sizeof(t))&&verified);
 strcpy(t.entity,"light.amihass_sample_old");strcpy(chosen.id,"sensor.amihass_sample_new");assert(replace_tile_draft(&d,&t,&chosen,&c,&verified)&&!t.action[0]&&!strcmp(t.label,"My custom label")&&t.gauge_max==9999&&t.span_rows==2);t=before;strcpy(t.entity,"light.amihass_sample_old");strcpy(chosen.id,"light.amihass_sample_new");known=0;assert(replace_tile_draft(&d,&t,&chosen,&c,&verified)&&!t.action[0]&&!verified);before=t;assert(!ah_dashboard_repair(&t,"../invalid",&c,1)&&!memcmp(&t,&before,sizeof(t)));assert(!ah_dashboard_repair(&t,t.entity,&c,1));puts("Repair: cancellation/source isolation, retained label/layout/settings, compatible actions and safe unsupported/unknown actions passed.");return 0;}
'''
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99','-Wno-deprecated-declarations','-I'+str(root/'SDK'),'-I'+str(root/'include'),str(p/'test.c'),str(root/'src/core.c'),str(root/'src/dashboard_layout.c'),'-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],check=True)
