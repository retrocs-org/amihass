"""A diagnostic observer must not change the completed stage's memory minimum."""
from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'tests/native_performance_check.c').read_text();s=s[s.index('static int report('):s.index('int main(void)')]
program=r'''
#include <stdio.h>
#include <assert.h>
struct AmiHASSClient {int unused;};
static unsigned long minimum=1500;
#define TICKS_PER_SECOND 50
static unsigned long sample(void){return 1700;}
static unsigned long ticks(void){return 250;}
static int tracked(struct AmiHASSClient *c,unsigned long *value){(void)c;minimum=900;*value=2500;return 1;}
'''+s+r'''
int main(void){struct AmiHASSClient c;assert(report(&c,"observer",2000,200,1,2500));assert(minimum==900);return 0;}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.c').write_text(program);cmd=[os.environ.get('CC','cc'),'-std=c99',str(p/'test.c'),'-o',str(p/'test')]
 if os.environ.get('SANITIZE')=='1':cmd+=['-fsanitize=address,undefined']
 subprocess.run(cmd,check=True);result=subprocess.check_output([str(p/'test')],text=True)
 assert 'fast_min=1500 ' in result and 'observed_peak=500 ' in result and 'retained=300 ' in result,result
 print('Performance report: completed-stage minimum and peak remain consistent when the diagnostic observer allocates memory.')
