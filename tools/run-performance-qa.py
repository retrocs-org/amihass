#!/usr/bin/env python3
"""Sample-only CPU/small-screen matrix; preserve all existing emulator sessions."""
import argparse, hashlib, json, re, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
APP=Path('/Applications/Amiga Workbench.app')

def wait_slot(seconds):
    deadline=time.monotonic()+seconds;notice=False
    while any(s.endswith(('/fs-uae','/AmigaWorkbench')) for s in subprocess.check_output(['ps','-axo','comm'],text=True).splitlines()):
        if time.monotonic()>=deadline:raise SystemExit('Existing emulator preserved; test slot did not become available.')
        if not notice:print('Waiting for the existing emulator; it will not be interrupted.',flush=True);notice=True
        time.sleep(2)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--cpus',default='68020,68030')
    parser.add_argument('--wait-seconds',type=int,default=0)
    parser.add_argument('--suites',default='performance,dashboard-choice,sample-bridge,preferences,token-input,diagnostics')
    args=parser.parse_args()
    cpus=args.cpus.split(',');suites=args.suites.split(',')
    if not suites or len(set(suites))!=len(suites) or any(s not in ('performance','dashboard-choice','sample-bridge','preferences','token-input','diagnostics','settings-backup') for s in suites):parser.error('Unknown or duplicate suite')
    if not cpus or len(set(cpus))!=len(cpus) or any(c not in ('68020','68030') for c in cpus):parser.error('Use 68020,68030')
    if args.wait_seconds<0:parser.error('Wait must be non-negative')
    wait_slot(args.wait_seconds)
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    measurements=[]
    for cpu in cpus:
        cfg=json.loads((APP/'Contents/Resources/settings.json').read_text())
        cfg.update(cpu=cpu,memoryMB=8,width=640,height=256,shared=[],fullscreen=False,profileName='AmiHASS-performance-'+cpu)
        cfg['expansions']['accelerator']='none'
        config=output/('machine-'+cpu+'.json');config.write_text(json.dumps(cfg,indent=2)+'\n')
        for suite in suites:
            wait_slot(args.wait_seconds)
            target=output/(cpu+'-'+suite)
            hashes={name:hashlib.sha256((ROOT/'build/qa'/name).read_bytes()).hexdigest() for name in ('AmiHASSService','AmiHASSDashboard','AmiHASSPerformanceCheck')}
            definition=json.loads((ROOT/'qa'/(suite+'.json')).read_text())
            definition.update(name=definition['name']+'; verified 640x256 '+cpu,application='QATests:AmiHASSSmallScreen',arguments=[suite],timeoutSeconds=definition['timeoutSeconds']+30)
            qa=output/('verified-'+cpu+'-'+suite+'.json');qa.write_text(json.dumps(definition,indent=2)+'\n')
            subprocess.run([str(APP/'Contents/MacOS/AmigaWorkbench'),'--config',str(config),'--workbench','workbench-3.2.1','--mount','QATests:'+str(ROOT/'build/qa'),'--test',str(qa),'--output',str(target)],check=True,cwd=ROOT)
            logs=list(target.glob('profile/Installations/*/CPUs/*/AutoRun/launch.log'))
            if not logs or not any('SCREEN width=640 height=256' in log.read_text(errors='replace') for log in logs):
                raise RuntimeError('Actual Workbench screen size was not verified: '+str(target))
            if suite=='performance':
                logs=list(target.glob('profile/Installations/*/CPUs/*/AutoRun/launch.log'))
                rows=[]
                for log in logs:
                    for line in log.read_text(errors='replace').splitlines():
                        if line.startswith('PERF '):
                            values=dict((key,int(value)) for key,value in re.findall(r'(\w+)=(\d+)',line))
                            if values.get('observed_peak')!=max(0,values['fast_before']-values['fast_min']) or values.get('retained')!=max(0,values['fast_before']-values['fast_after']):
                                raise RuntimeError('Inconsistent memory measurements: '+line)
                            rows.append(dict(phase=line.split()[1],**values))
                if {row['phase'] for row in rows}!={'discovery','cached_queries','camera','idle'}:
                    raise RuntimeError('Performance output incomplete: '+str(target))
                measurements.append(dict(cpu=cpu,zorro_iii_mb=8,motherboard_mb=8,chip_mb=2,screen=[640,256],sample_only=True,sha256=hashes,stages=rows))
                (output/'measurements.json').write_text(json.dumps(measurements,indent=2)+'\n')
    print('Completed sample-only CPU and 640x256 UI matrix. See per-run guest logs; emulator timings are not hardware benchmarks.')

if __name__=='__main__':main()
