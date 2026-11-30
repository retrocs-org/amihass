/* Whitelisted Dashboard data only. Server configuration/tokens are never read. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "settings_backup.h"
#include "dashboard_extras.h"
#define SETTINGS_LIMIT 196608L
static unsigned int restore_error;
unsigned int ah_settings_error(void){return restore_error;}
static const char *setting_path(const struct AHSettingsPaths *p,unsigned int i){return i==0?p->book:i==1?p->profiles:i==2?p->favourites:p->camera;}
static int file_exists(const char *p){FILE *f=fopen(p,"rb");if(!f)return 0;fclose(f);return 1;}
static int save_part(const struct AHSettingsBackup *b,unsigned int i,const char *path)
{return i==0?ah_dashboard_book_save(&b->book,path):i==1?ah_profiles_save(&b->profiles,path):i==2?ah_favourites_save(&b->favourites,path):ah_camera_policy_save(path,b->camera_interval);}
static int load_part(struct AHSettingsBackup *b,unsigned int i,const char *path)
{FILE *f;char header[32],line[40],extra;unsigned int n;if(i==0)return ah_dashboard_book_load(&b->book,path);if(i==1){FILE *check=fopen(path,"rb");if(!check)return ah_file_missing(path);fclose(check);return ah_profiles_load_strict(&b->profiles,path); }if(i==2)return ah_favourites_load(&b->favourites,path);f=fopen(path,"rb");if(!f){b->camera_interval=0;return ah_file_missing(path);}if(!fgets(header,sizeof(header),f)||strcmp(header,"AMIHASSCAMERA1\n")||!fgets(line,sizeof(line),f)||sscanf(line,"%u %c",&n,&extra)!=1||fgetc(f)!=EOF||!ah_camera_interval_valid(n)){fclose(f);return 0;}fclose(f);b->camera_interval=n;return 1;}
static unsigned long temporary_serial;
static void temporary(char path[400],const void *owner){sprintf(path,"T:AmiHASS-settings-%p-%lu",owner,++temporary_serial);}
int ah_settings_collect(struct AHSettingsBackup *b,const struct AHSettingsPaths *p)
{unsigned int i;memset(b,0,sizeof(*b));if(!ah_settings_recover(p))return 0;for(i=0;i<4;++i){const char *path=setting_path(p,i);if(!load_part(b,i,path))return 0;}return 1;}
static int suffix(char out[400],const char *path,const char *tail)
{if(strlen(path)+strlen(tail)>=400)return 0;sprintf(out,"%s%s",path,tail);return 1;}
int ah_settings_export(const struct AHSettingsBackup *b,const char *path)
{FILE *f=NULL,*part=NULL;char work[400],fresh[400],backup[400],line[512];unsigned int i;size_t n;long size;int ok=0,had=0;temporary(work,b);if(!suffix(fresh,path,".new")||!suffix(backup,path,".old")||strlen(path)<7||strcmp(path+strlen(path)-7,".ahsafe"))return 0;
 f=fopen(fresh,"wb");if(!f)return 0;if(fputs("AMIHASSSETTINGS1\n",f)<0)goto done;
 for(i=0;i<4;++i){if(!save_part(b,i,work))goto done;part=fopen(work,"rb");if(!part||fseek(part,0,SEEK_END)||(size=ftell(part))<1||size>SETTINGS_LIMIT||fseek(part,0,SEEK_SET))goto done;if(fprintf(f,"SECTION %u %ld\n",i,size)<0)goto done;while((n=fread(line,1,sizeof(line),part))>0)if(fwrite(line,1,n,f)!=n)goto done;if(ferror(part))goto done;fclose(part);part=NULL;remove(work);}
 if(fclose(f)){f=NULL;goto done;}f=NULL;had=file_exists(path);if(had){if(remove(backup)&&!ah_file_missing(backup))goto done;if(rename(path,backup))goto done;}if(rename(fresh,path)){if(had)rename(backup,path);goto done;}remove(backup);ok=1;
done:if(part)fclose(part);if(f)fclose(f);remove(work);if(!ok)remove(fresh);return ok;}
int ah_settings_import(struct AHSettingsBackup *out,const char *path)
{struct AHSettingsBackup *b;FILE *f,*part=NULL;char header[80],work[400],buffer[512],extra;unsigned int i,index;long bytes,total=0;size_t n;int ok=0;temporary(work,out);f=fopen(path,"rb");if(!f)return 0;b=calloc(1,sizeof(*b));if(!b){fclose(f);return 0;}if(!fgets(header,sizeof(header),f)||strcmp(header,"AMIHASSSETTINGS1\n"))goto done;
 for(i=0;i<4;++i){if(!fgets(header,sizeof(header),f)||sscanf(header,"SECTION %u %ld %c",&index,&bytes,&extra)!=2||index!=i||bytes<1||bytes>SETTINGS_LIMIT||(total+=bytes)>SETTINGS_LIMIT)goto done;part=fopen(work,"wb");if(!part)goto done;while(bytes){n=bytes>(long)sizeof(buffer)?sizeof(buffer):(size_t)bytes;if(fread(buffer,1,n,f)!=n||fwrite(buffer,1,n,part)!=n)goto done;bytes-=(long)n;}if(fclose(part)){part=NULL;goto done;}part=NULL;if(!load_part(b,i,work))goto done;remove(work);}
 if(fgetc(f)!=EOF||ferror(f))goto done;*out=*b;ok=1;
done:if(part)fclose(part);fclose(f);remove(work);free(b);return ok;}
/* The journal has no paths from the archive. Restore targets are fixed owned
 * files supplied by the app; interruption before COMMIT rolls everything back. */

/* Separate commit marker: the classic runtime supports rb/wb, but not a/r+.
 * Publish the marker only after every replacement has closed successfully.
 * A partial marker rolls back; cleanup retains journal+marker until complete. */
static int commit_valid(const char *path)
{FILE *f;char line[32];int valid;f=fopen(path,"rb");if(!f)return 0;valid=fgets(line,sizeof(line),f)&&!strcmp(line,"AMIHASSCOMMIT1\n")&&fgetc(f)==EOF&&!ferror(f);fclose(f);return valid;}
int ah_settings_recover(const struct AHSettingsPaths *p)
{FILE *f;char line[64],old[400],stage[400],commit[400],extra;unsigned int flags=0,i;int committed=0,ok=1;if(!suffix(commit,p->journal,".commit"))return 0;f=fopen(p->journal,"rb");if(!f){if(!ah_file_missing(p->journal))return 0;if(remove(commit)&&!ah_file_missing(commit))return 0;return 1;}if(!fgets(line,sizeof(line),f)||strcmp(line,"AMIHASSRESTORE1\n")||!fgets(line,sizeof(line),f)||sscanf(line,"%u %c",&flags,&extra)!=1||flags>15||fgetc(f)!=EOF||ferror(f)){fclose(f);return 0;}fclose(f);committed=commit_valid(commit);
 for(i=0;i<4;++i){const char *target=setting_path(p,i);if(!suffix(old,target,".restore-old")||!suffix(stage,target,".restore"))return 0;if(!committed){if(flags&(1U<<i)){if(file_exists(old)){if(remove(target)&&!ah_file_missing(target))ok=0;else if(rename(old,target))ok=0;}}else if(remove(target)&&!ah_file_missing(target))ok=0;}if(committed&&remove(old)&&!ah_file_missing(old))ok=0;if(remove(stage)&&!ah_file_missing(stage))ok=0;}
 if(ok&&remove(p->journal))ok=0;if(ok&&remove(commit)&&!ah_file_missing(commit))ok=0;return ok;}
int ah_settings_restore(const struct AHSettingsBackup *b,const struct AHSettingsPaths *p)
{FILE *f;char stage[400],old[400],commit[400];unsigned int i,flags=0;int ok=0;restore_error=1;if(!suffix(commit,p->journal,".commit")||!ah_settings_recover(p))return 0;
 for(i=0;i<4;++i){const char *target=setting_path(p,i);restore_error=2+i;if(!suffix(stage,target,".restore")||!suffix(old,target,".restore-old")||file_exists(old)||!save_part(b,i,stage))goto cleanup;if(file_exists(target))flags|=1U<<i;else if(!ah_file_missing(target))goto cleanup;}
 restore_error=6;f=fopen(p->journal,"wb");if(!f)goto cleanup;ok=fprintf(f,"AMIHASSRESTORE1\n%u\n",flags)>0;if(fclose(f))ok=0;if(!ok){remove(p->journal);goto cleanup;}
 for(i=0;i<4;++i){const char *target=setting_path(p,i);restore_error=7+i;suffix(stage,target,".restore");suffix(old,target,".restore-old");if((flags&(1U<<i))&&rename(target,old)){ok=0;break;}if(rename(stage,target)){ok=0;break;}}
 if(ok){restore_error=11;f=fopen(commit,"wb");if(!f)ok=0;else{ok=fputs("AMIHASSCOMMIT1\n",f)>=0;if(fclose(f))ok=0;}}
 /* A failed close must not be mistaken for a committed transaction. */
 if(!ok&&remove(commit)&&!ah_file_missing(commit))goto cleanup;if(ok)restore_error=12;if(!ah_settings_recover(p))ok=0;if(ok)restore_error=0;
cleanup:for(i=0;i<4;++i)if(suffix(stage,setting_path(p,i),".restore"))remove(stage);return ok;}
