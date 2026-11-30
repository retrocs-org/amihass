/* Disposable guest only: set and verify a real PAL 640x256 Workbench screen. */
#include <exec/types.h>
#include <dos/dostags.h>
#include <intuition/intuition.h>
#include <graphics/displayinfo.h>
#include <proto/exec.h>
#include <proto/dos.h>
#include <proto/intuition.h>
#include <stdio.h>
#include <string.h>
struct IntuitionBase *IntuitionBase=NULL;
long __stack=32768;
static void word(FILE *f,unsigned int v){fputc((v>>8)&255,f);fputc(v&255,f);}
static void number(FILE *f,unsigned long v){word(f,(unsigned int)(v>>16));word(f,(unsigned int)v);}
int main(int argc,char **argv)
{FILE *f;struct Screen *screen;const char *command=NULL;int i,ok=0;BPTR in,out;LONG rc;
 setvbuf(stdout,NULL,_IONBF,0);if(argc!=2)return 10;
 if(!strcmp(argv[1],"performance"))command="QATests:AmiHASSPerformanceCheck";
 else if(!strcmp(argv[1],"dashboard-choice"))command="QATests:AmiHASSDashboard CHOICE-SELFTEST";
 else if(!strcmp(argv[1],"settings-backup"))command="QATests:AmiHASSSettingsCheck";
 else if(!strcmp(argv[1],"sample-bridge"))command="QATests:AmiHASSConnectionCheck SAMPLE-BRIDGE";
 else if(!strcmp(argv[1],"preferences"))command="QATests:AmiHASSConnectionCheck PREFERENCES";
 else if(!strcmp(argv[1],"token-input"))command="QATests:AmiHASSConnectionCheck TOKEN-INPUT";
 else if(!strcmp(argv[1],"diagnostics"))command="QATests:AmiHASSReliabilityCheck HEALTH";
 if(!command)return 10;IntuitionBase=(struct IntuitionBase*)OpenLibrary("intuition.library",39);if(!IntuitionBase)return 10;
 f=fopen("RAM:AmiHASS-small.prefs","wb");if(!f)goto done;
 fwrite("FORM",1,4,f);number(f,54);fwrite("PREFPRHD",1,8,f);number(f,6);for(i=0;i<6;++i)fputc(0,f);
 fwrite("SCRM",1,4,f);number(f,28);for(i=0;i<4;++i)number(f,0);number(f,PAL_MONITOR_ID|HIRES_KEY);word(f,640);word(f,256);word(f,2);word(f,0);if(fclose(f))goto done;
 /* No app windows have been opened by this test. USE affects only the guest's
  * volatile preferences; test mode already owns a copied disposable system. */
 CloseWorkBench();in=Open("NIL:",MODE_OLDFILE);out=Open("NIL:",MODE_NEWFILE);if(!in||!out){if(in)Close(in);if(out)Close(out);goto done;}
 rc=SystemTags("SYS:Prefs/ScreenMode FROM RAM:AmiHASS-small.prefs USE",SYS_Input,in,SYS_Output,out,NP_StackSize,32768UL,TAG_DONE);Close(in);Close(out);if(rc)goto done;Delay(100);OpenWorkBench();Delay(100);
 for(i=0;i<300;++i){screen=LockPubScreen("Workbench");if(screen){int width=screen->Width,height=screen->Height;UnlockPubScreen(NULL,screen);if(!i||!(i%50)||(width==640&&height==256))printf("SCREEN width=%d height=%d\n",width,height);if(width==640&&height==256){ok=1;break;}}Delay(5);}if(!ok)goto done;
 rc=SystemTags((STRPTR)command,SYS_Input,Input(),SYS_Output,Output(),NP_StackSize,65536UL,TAG_DONE);ok=rc==0;printf("QA small-screen child returned %ld\n",rc);
done:DeleteFile("RAM:AmiHASS-small.prefs");if(IntuitionBase)CloseLibrary((struct Library*)IntuitionBase);if(!ok)puts("FAIL: verified 640x256 guest screen or child test");return ok ? 0:10;}
