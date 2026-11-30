"""Exercise production panel keyboard dispatch, including disabled/repeat guards."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'src/panel.c').read_text();s=s[s.index('int nd_panel_event('):s.index('const char *nd_panel_get(')]
program=r'''
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "nd_panel.h"
typedef unsigned long ULONG;typedef unsigned short UWORD;
#define IDCMP_RAWKEY 1
#define IDCMP_GADGETUP 2
#define IDCMP_CLOSEWINDOW 3
#define IDCMP_REFRESHWINDOW 4
#define IEQUALIFIER_CONTROL 1
#define IEQUALIFIER_RCOMMAND 2
#define IEQUALIFIER_REPEAT 4
#define GT_VisualInfo 1
#define TAG_DONE 0
#define TRUE 1
struct Gadget {unsigned int GadgetID;};struct Window {void *UserPort,*RPort;};
struct IntuiMessage {ULONG Class;UWORD Code,Qualifier;void *IAddress;};
struct NDPanel {struct Window *window;unsigned int count,buttons_count,save_id,server_count,server_selected,choice_index[12],retry_index;unsigned long choices,sliders;int secret_shown,group_top,source_index;void *visual;};
static struct IntuiMessage messages[8];static int next,total,replies,disabled;
static struct IntuiMessage *GT_GetIMsg(void *port){(void)port;return next<total ? &messages[next++]:NULL;}
static void GT_ReplyIMsg(struct IntuiMessage *m){assert(m);++replies;}
static void GT_BeginRefresh(void *p){(void)p;}static void GT_EndRefresh(void *p,int x){(void)p;(void)x;}static void panel_logo(void *p){(void)p;}
static void DrawBevelBox(void *p,int a,int b,int c,int d,int e,ULONG f,int g){(void)p;(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;(void)g;}
int nd_panel_enabled(struct NDPanel *p,unsigned int id){(void)p;return id!=(unsigned int)disabled;}
void nd_panel_enable(struct NDPanel *p,unsigned int id,int e){(void)p;(void)id;(void)e;}
int nd_panel_reconnect(struct NDPanel *p){(void)p;return 0;}
void nd_panel_show_secret(struct NDPanel *p,int n){p->secret_shown=n;}
static void key(unsigned int code,unsigned int qualifier){memset(messages,0,sizeof(messages));next=replies=0;total=1;messages[0].Class=IDCMP_RAWKEY;messages[0].Code=code;messages[0].Qualifier=qualifier;}
'''+s+r'''
int main(void){struct NDPanel p;struct Window w;struct Gadget g;memset(&p,0,sizeof(p));memset(&w,0,sizeof(w));p.window=&w;p.buttons_count=5;p.save_id=103;
 key(0x50,0);assert(nd_panel_event(&p)==100&&replies==1);key(0x54,0);assert(nd_panel_event(&p)==104);key(0x55,0);assert(!nd_panel_event(&p));
 disabled=100;key(0x50,0);assert(!nd_panel_event(&p));disabled=0;key(0x51,IEQUALIFIER_REPEAT);assert(!nd_panel_event(&p));key(0x51,IEQUALIFIER_CONTROL);assert(!nd_panel_event(&p));key(0xd1,0);assert(!nd_panel_event(&p));
 key(0x21,IEQUALIFIER_CONTROL);assert(nd_panel_event(&p)==103);disabled=103;key(0x21,IEQUALIFIER_CONTROL);assert(!nd_panel_event(&p));disabled=0;key(0x45,0);assert(nd_panel_event(&p)==-1);
 key(0,0);g.GadgetID=2;messages[0].Class=IDCMP_GADGETUP;messages[0].IAddress=&g;messages[0].Code=3;p.count=2;p.choices=2;assert(nd_panel_event(&p)==2&&p.choice_index[1]==3);
 puts("Panel keyboard: function keys, disabled/repeat/modifier/release guards, Save, Escape and cycle events passed.");return 0;}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99','-I'+str(root/'include'),str(p/'test.c'),'-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);subprocess.run([str(p/'test')],check=True)
