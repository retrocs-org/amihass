#ifndef AH_SETTINGS_BACKUP_H
#define AH_SETTINGS_BACKUP_H
#include "dashboard.h"
#include "dashboard_profile.h"
#include "dashboard_favourites.h"
struct AHSettingsBackup {struct AHDashboardBook book;struct AHPageProfiles profiles;struct AHFavourites favourites;unsigned int camera_interval;};
struct AHSettingsPaths {const char *book,*profiles,*favourites,*camera,*journal;};
int ah_settings_collect(struct AHSettingsBackup*,const struct AHSettingsPaths*);
int ah_settings_export(const struct AHSettingsBackup*,const char*);
int ah_settings_import(struct AHSettingsBackup*,const char*);
/* Recover an interrupted multi-file restore before loading any Dashboard data. */
int ah_settings_recover(const struct AHSettingsPaths*);
unsigned int ah_settings_error(void);
int ah_settings_restore(const struct AHSettingsBackup*,const struct AHSettingsPaths*);
#endif
