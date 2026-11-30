#ifndef AH_DASHBOARD_HOMES_H
#define AH_DASHBOARD_HOMES_H
#include "settings_backup.h"
#define AH_HOMES_DIR "ENVARC:AmiHASS/Homes"
int ah_home_path(const char*,const char*,char*,unsigned int);
/* 1 saved snapshot; 0 new empty home; -1 invalid/unreadable, output unchanged. */
int ah_home_load(struct AHSettingsBackup*,const char*,const char*);
int ah_home_save(const struct AHDashboardBook*,const struct AHPageProfiles*,const char*);
#endif
