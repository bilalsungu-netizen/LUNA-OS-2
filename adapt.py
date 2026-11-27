#!/usr/bin/env python3
"""Generate a non-active M14/A17 configuration from verified stock metadata.
Never run an unqualified firmware build. Original upstream files remain intact.
"""
import argparse, hashlib, json, pathlib, re, subprocess
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/'profile.json').read_text())
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def quote(v):
    need(re.fullmatch(r'[a-zA-Z0-9 _,./-]+',v),'Unexpected profile value')
    return '"'+v+'"'
def make(src,out):
    gen=src/'scripts/internal/gen_config_file.sh'
    essi=src/'unica/configs/essi.sh'
    need(gen.is_file() and essi.is_file() and (src/'LICENSE').is_file(),'Not a complete UN1CA/MonsterROM checkout')
    need('SOURCE_PLATFORM_SDK_VERSION=37' in essi.read_text(),'Not the reviewed SDK37 source family')
    out.mkdir(parents=True,exist_ok=False)
    fields=P['known_variables']; reference=P['reference_target_variables']
    required=sorted(set(re.findall(r'GET_BUILD_VAR\s+"((?:SOURCE|TARGET)_[A-Z0-9_]+)"\s*(?:\n|$)',gen.read_text())))
    # A first shipping API is not proof of the effective ro.board.api_level.
    pending=[k for k in required if k not in fields]
    def render(prefix):
        lines=['# LUNA OS M14/A17 - candidate, NOT a qualified build config.', '# Original upstream licenses and copyrights remain unchanged.', 'echo "LUNA: candidate only; unresolved prerequisites; build blocked" >&2', 'return 1 2>/dev/null || exit 1','']
        lines.extend(k+'='+quote(v) for k,v in sorted(fields.items()) if k.startswith(prefix))
        if prefix=='TARGET_':
            lines.append('TARGET_ASSERT_MODEL=("SM-M146B")')
            lines.extend('# Reference to verify against stock: '+k+'='+quote(v) for k,v in sorted(reference.items()))
        else:
            lines.append('# A17 exact build A176BXXU8DZJ5; no S26/S21 FE extras authorized.')
            lines.append('SOURCE_EXTRA_FIRMWARES=()')
        lines.extend('# TODO verify '+k for k in pending if k.startswith(prefix))
        return '\n'.join(lines)+'\n'
    for name,prefix in [('target/m14x/config.sh','TARGET_'),('unica/configs/essi_a17_candidate.sh','SOURCE_')]:
        f=out/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(render(prefix));subprocess.run(['bash','-n',str(f)],check=True)
    files=['scripts/internal/gen_config_file.sh','unica/configs/essi.sh','scripts/make_rom.sh','buildenv.sh','LICENSE']
    report={'status':'BLOCKED_NOT_FLASHABLE','upstream_commit':subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip(),'upstream_sha256':{n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in files},'missing_required_config':pending,'hardware_review':P['review_required'],'profile':P,'upstream_unchanged':True}
    (out/'LUNA_ADAPTER_STATUS.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'UPSTREAM_LICENSE').write_bytes((src/'LICENSE').read_bytes())
    print('Candidate device/source configs generated. Full build intentionally blocked. Unresolved variables:',len(pending))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',required=True,type=pathlib.Path);a.add_argument('--out',required=True,type=pathlib.Path);x=a.parse_args();make(x.source,x.out)
