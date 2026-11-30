"""0.4 migration, non-destructive room merge and keyboard/camera policies."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
program=r'''
#include <assert.h>
#include <string.h>
#include <stdio.h>
#include "dashboard_extras.h"
#include "ah_log.h"
#include "panel_geometry.h"
int main(void){struct AHDashboardBook a,b;struct AHDashboardLayout room,merged,before;unsigned int added,kept,i;FILE *f;
 assert(ah_panel_row_pitch(8,21,235)==20&&ah_panel_row_pitch(10,21,235)==16&&!ah_panel_row_pitch(12,21,235)&&!ah_panel_row_pitch(13,21,500));
 ah_dashboard_book_defaults(&a);strcpy(a.pages[0].tiles[0].entity,"light.fixture");strcpy(a.pages[0].tiles[0].label,"My lamp");strcpy(a.pages[0].tiles[0].action,"Toggle");a.pages[0].tiles[0].refresh=300;a.pages[0].tiles[0].camera_refresh=1;
 assert(ah_dashboard_book_save(&a,"layout")&&ah_dashboard_book_load(&b,"layout")&&!memcmp(&a,&b,sizeof(a)));a.pages[0].tiles[0].camera_refresh=2;assert(!ah_dashboard_book_save(&a,"bad"));a.pages[0].tiles[0].camera_refresh=1;
 f=fopen("v5","wb");fputs("AMIHASSDASH5\n1 0 0 1\nLegacy\n1 1\nCamera\ncamera.fixture\n\n0 0 0 0 0\n",f);fclose(f);assert(ah_dashboard_book_load(&b,"v5")&&b.read_only&&!b.pages[0].tiles[0].camera_refresh);
 ah_dashboard_defaults(&room);strcpy(room.tiles[0].entity,"light.fixture");strcpy(room.tiles[0].label,"Changed server name");strcpy(room.tiles[1].entity,"camera.fixture");strcpy(room.tiles[1].label,"Camera");strcpy(room.tiles[1].action,"Snapshot");
 before=a.pages[0];assert(ah_dashboard_room_merge(&merged,&a.pages[0],&room,&added,&kept)&&added==1&&kept==1);assert(!memcmp(&merged.tiles[0],&before.tiles[0],sizeof(before.tiles[0]))&&!strcmp(merged.tiles[1].entity,"camera.fixture")&&!merged.tiles[1].action[0]&&!strcmp(merged.name,before.name));
 /* Bounded discovery omission is never treated as deletion. */
 memset(room.tiles,0,sizeof(room.tiles));assert(ah_dashboard_room_merge(&merged,&before,&room,&added,&kept)&&!added&&kept==1&&!memcmp(&merged,&before,sizeof(before)));
 before.columns=1;before.rows=6;for(i=0;i<6;++i){sprintf(before.tiles[i].entity,"sensor.old_%u",i);strcpy(before.tiles[i].label,"Keep");}strcpy(room.tiles[0].entity,"sensor.new");merged=before;assert(!ah_dashboard_room_merge(&merged,&before,&room,&added,&kept)&&!memcmp(&merged,&before,sizeof(before)));
 assert(ah_camera_tile_interval(0,300)==300&&!ah_camera_tile_interval(1,300)&&ah_camera_tile_interval(60,300)==60&&!ah_camera_tile_interval(2,300));
 ah_dashboard_defaults(&room);room.columns=2;room.rows=3;assert(ah_dashboard_key_select(&room,0,0x42,0)==1&&ah_dashboard_key_select(&room,0,0x42,1)==5&&ah_dashboard_key_select(&room,0,0x4f,0)==0&&ah_dashboard_key_select(&room,1,0x4e,0)==1&&ah_dashboard_key_select(&room,1,0x4d,0)==3&&ah_dashboard_key_select(&room,3,0x4c,0)==1&&ah_dashboard_key_select(&room,0,0x44,0)==0);
 assert(ah_log_connection_line("Connection: native HTTP fell back to curl")&&ah_log_connection_line("Home Assistant connection established.")&&!ah_log_connection_line("Low memory mode: unused libraries reclaimed."));
 puts("0.4: v5 migration/v6 camera overrides, transactional room merge preserving edits, full-page refusal, key navigation and timeline filtering passed.");return 0;}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99','-Wno-deprecated-declarations','-I'+str(root/'include'),'-I'+str(root/'SDK'),str(p/'test.c'),str(root/'src/dashboard_layout.c'),str(root/'src/core.c'),'-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],cwd=p,check=True)
