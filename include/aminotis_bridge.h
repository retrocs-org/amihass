#ifndef AH_AMINOTIS_BRIDGE_H
#define AH_AMINOTIS_BRIDGE_H
#include "push_state.h"
/* state: 0 unconfigured/starting, 1 connected, 2 lost, 3 rejected,
 * 4 manually disconnected, 5 sample. No URLs or credentials are posted. */
void ah_notis_step(int enabled,int state,const char *source,const struct AHNote *notes,int count,unsigned long now);
unsigned long ah_notis_signals(void);
void ah_notis_close(void);
#endif
