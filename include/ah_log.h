#ifndef AMIHASS_LOG_H
#define AMIHASS_LOG_H
#include "connection_errors.h"
#define AH_LOG_FILE "T:AmiHASS-Service.log"
#define AH_LOG_PREVIOUS "T:AmiHASS-Service.log.old"
#define AH_LOG_LIMIT 32768L
#define AH_LOG_LINES 128
/* Fixed events and numeric codes only: never pass tokens or response bodies. */
enum AHLogEvent {
 AH_LOG_SERVICE_STARTED,AH_LOG_SERVICE_STOPPING,AH_LOG_SERVICE_STOPPED,
 AH_LOG_SETTINGS_RELOADED,AH_LOG_NETWORK_READY,AH_LOG_NETWORK_DOWN,
 AH_LOG_TEST_HTTP,AH_LOG_TEST_HTTPS,AH_LOG_TEST_OK,AH_LOG_TEST_FAILED,
 AH_LOG_TEST_NO_NETWORK,AH_LOG_TEST_BUSY,AH_LOG_TEST_CONFIG,
 AH_LOG_TEST_NO_CURL,AH_LOG_TEST_PREPARE,AH_LOG_TEST_CANCELLED,
 AH_LOG_STATE_FAILED,AH_LOG_CATALOG_FAILED,AH_LOG_ACTION_FAILED,
 AH_LOG_SERVER_SAVED,AH_LOG_SERVER_REMOVED,AH_LOG_SAVE_FAILED,
 AH_LOG_DOWNLOAD_FAILED,AH_LOG_SERVICE_UNCONFIGURED,
 AH_LOG_SERVER_CONNECTED,AH_LOG_SERVER_LOST,AH_LOG_RETRY_PAUSED,AH_LOG_MEMORY_RECLAIM,
 AH_LOG_ACTION_BLOCKED,AH_LOG_SELECTION_FULL,AH_LOG_NATIVE_FALLBACK,
 AH_LOG_PUSH_FALLBACK,AH_LOG_PUSH_READY,AH_LOG_CONNECT_ATTEMPT,AH_LOG_AUTH_PAUSED,AH_LOG_REQUEST_OK
};
/* Timeline accepts fixed local diagnostic phrases only; no network requests. */
static int ah_log_connection_line(const char *line)
{static const char *words[]={"Connection", "connection", "Network", "network", "Certificate", "TLS", "HTTP", "Request", "Server settings", "credentials", "retry", "reconnect", "Service start", "Service stop", "Service reload", 0};unsigned int i;for(i=0;words[i];++i){const char *p=line;unsigned int j;for(;*p;++p){for(j=0;words[i][j]&&p[j]==words[i][j];++j){}if(!words[i][j])return 1;}}return 0;}
void ah_log_event(enum AHLogEvent event,long code);
void amihass_logs_ui(void);
#endif
