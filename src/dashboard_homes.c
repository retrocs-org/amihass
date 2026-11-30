/* Per-home book/profile snapshots. Never applies favourite or camera globals. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "dashboard_homes.h"
#include "dashboard_source.h"
#include "recovery_io.h"
int ah_home_path(const char *root,const char *key,char *out,unsigned int cap)
{char name[32];if(!root||!key||!key[0]||!ah_source_key_valid(key))return 0;if(!strcmp(key,"sample"))strcpy(name,"sample.ahsafe");else sprintf(name,"h-%.16s.ahsafe",key+2);if(strlen(root)+strlen(name)+2>cap)return 0;sprintf(out,"%s/%s",root,name);return 1;}
int ah_home_load(struct AHSettingsBackup *out,const char *root,const char *key)
{char path[300];FILE *f;struct AHSettingsBackup *draft;int ok;if(!ah_home_path(root,key,path,sizeof(path)))return -1;f=fopen(path,"rb");if(!f){if(!ah_file_missing(path))return -1;memset(out,0,sizeof(*out));ah_dashboard_book_defaults(&out->book);strcpy(out->book.source,key);strcpy(out->book.source_name,!strcmp(key,"sample")?"Sample home":"Home Assistant");return 0;}fclose(f);draft=calloc(1,sizeof(*draft));if(!draft)return -1;ok=ah_settings_import(draft,path)&&!strcmp(draft->book.source,key);if(ok)*out=*draft;free(draft);return ok?1:-1;}
int ah_home_save(const struct AHDashboardBook *book,const struct AHPageProfiles *profiles,const char *root)
{char path[300];struct AHSettingsBackup *draft;int found,ok;if(!ah_home_path(root,book->source,path,sizeof(path)))return 0;draft=calloc(1,sizeof(*draft));if(!draft)return 0;found=ah_home_load(draft,root,book->source);if(found<0){free(draft);return 0;}memset(draft,0,sizeof(*draft));draft->book=*book;draft->profiles=*profiles;ok=ah_settings_export(draft,path);free(draft);return ok;}
