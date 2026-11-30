/* Sample-only file transaction QA: never reads installed settings. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "settings_backup.h"
#include "dashboard_extras.h"
long __stack=65536;
static int put(const char *path,const char *text){FILE *f=fopen(path,"wb");int ok;if(!f)return 0;ok=fputs(text,f)>=0;if(fclose(f))ok=0;return ok;}
int main(void)
{struct AHSettingsBackup *a=calloc(1,sizeof(*a)),*b=calloc(1,sizeof(*b));struct AHSettingsPaths p={"RAM:AH4-book","RAM:AH4-pages","RAM:AH4-favs","RAM:AH4-camera","RAM:AH4-journal"};struct AHFavourite favourite;struct AHPageProfile profile;unsigned int i;int ok=0;setvbuf(stdout,NULL,_IONBF,0);if(!a||!b)goto done;ah_dashboard_book_defaults(&a->book);strcpy(a->book.source,"sample");strcpy(a->book.source_name,"Sample home");a->book.large_text=a->book.high_contrast=1;a->camera_interval=300;memset(&favourite,0,sizeof(favourite));strcpy(favourite.source,"sample");strcpy(favourite.id,"light.amihass_sample_living_room");strcpy(favourite.name,"Sample lamp");if(!ah_favourite_set(&a->favourites,&favourite))goto done;memset(&profile,0,sizeof(profile));strcpy(profile.name,a->book.pages[0].name);profile.profile=AH_PROFILE_SLOW;profile.from=18;profile.until=23;if(!ah_profile_set(&a->profiles,&profile))goto done;
 {int ex=ah_settings_export(a,"RAM:AH4.ahsafe"),im=ex&&ah_settings_import(b,"RAM:AH4.ahsafe"),re=im&&ah_settings_restore(b,&p),co=re&&ah_settings_collect(a,&p),same=co&&!memcmp(&a->book,&b->book,sizeof(a->book));printf("QA: bundle export=%d import=%d restore=%d collect=%d same=%d camera=%u favourites=%u profiles=%u\n",ex,im,re,co,same,a->camera_interval,a->favourites.count,a->profiles.count);if(!same||a->camera_interval!=300||a->favourites.count!=1||a->profiles.count!=1)goto done;}
 puts("PASS: native complete settings export/import and first-install restore.");strcpy(a->book.source_name,"Updated sample");if(!ah_settings_restore(a,&p)||!ah_settings_collect(b,&p)||strcmp(b->book.source_name,"Updated sample"))goto done;puts("PASS: native replacement restore preserves a complete valid settings set.");
 if(rename(p.book,"RAM:AH4-book.restore-old")||!put(p.book,"interrupted")||!put(p.journal,"AMIHASSRESTORE1\n15\n")||!put("RAM:AH4-journal.commit","partial")||!ah_settings_recover(&p)||!ah_settings_collect(b,&p)||strcmp(b->book.source_name,"Updated sample"))goto done;puts("PASS: native partial commit marker rolls back the interrupted restore.");ok=1;
done:if(!ok)printf("FAIL: native settings transaction, stage %u.\n",ah_settings_error());remove("RAM:AH4.ahsafe");for(i=0;i<4;++i){const char *path=i==0?p.book:i==1?p.profiles:i==2?p.favourites:p.camera;remove(path);}remove(p.journal);remove("RAM:AH4-journal.commit");if(a)free(a);if(b)free(b);return ok?0:10;}
