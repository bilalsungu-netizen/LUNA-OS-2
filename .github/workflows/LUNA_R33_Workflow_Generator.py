#!/usr/bin/env python3
"""Generate R3.3 from the exact R3.2 workflow. Does not flash or publish anything."""
import argparse, pathlib, re, sys

def generate(s):
    def sub(old,new):
        nonlocal s
        if s.count(old)!=1: raise ValueError('R3.2 source mismatch: '+old[:100])
        s=s.replace(old,new,1)
    sub('name: LUNA OS 2.0 - S24 FE 8.5 M14 R3.2 - SDK 36 alignment preflight and gated image candidate','name: LUNA OS 2.0 - S24 FE 8.5 M14 R3.3 - qualification and OTA export')
    sub('      audit_only:\n', '''      preflight_only:
        description: Check prerequisites and build Update Center only (no firmware downloads)
        type: boolean
        default: true
      otatools_url:
        description: Trusted Android 16 otatools.zip HTTPS URL
        type: string
        default: ''
      otatools_sha256:
        description: Independently verified SHA256 of exact otatools.zip
        type: string
        default: ''
      audit_only:
''')
    sub('      - name: Build and verify mandatory LUNA Update Center first',r'''      - name: R3.3 verify OTA keys and host tool prerequisites
        env:
          LUNA_UPDATER_KEYSTORE_B64: ${{ secrets.LUNA_UPDATER_KEYSTORE_B64 }}
          LUNA_UPDATER_KEY_PASSWORD: ${{ secrets.LUNA_UPDATER_KEY_PASSWORD }}
          LUNA_OTA_PUBLIC_KEY_B64: ${{ secrets.LUNA_OTA_PUBLIC_KEY_B64 }}
          OTA_TOOLS_URL: ${{ inputs.otatools_url }}
          OTA_TOOLS_SHA: ${{ inputs.otatools_sha256 }}
        run: |
          set -euo pipefail
          umask 077
          mkdir -p "$LUNA_RESULT"
          python3 - <<'LUNA_R33_KEYS'
          import json,os
          from pathlib import Path
          names=['LUNA_UPDATER_KEYSTORE_B64','LUNA_UPDATER_KEY_PASSWORD','LUNA_OTA_PUBLIC_KEY_B64']
          r={'secrets_present':{n:bool(os.environ.get(n)) for n in names},'host_tools_supplied':bool(os.environ.get('OTA_TOOLS_URL') and os.environ.get('OTA_TOOLS_SHA')),'flashable':False}
          (Path(os.environ['LUNA_RESULT'])/'r33-prerequisites.json').write_text(json.dumps(r,indent=2)+'\n')
          print(json.dumps(r,indent=2))
          LUNA_R33_KEYS
          if [[ -n "$OTA_TOOLS_URL" || -n "$OTA_TOOLS_SHA" ]]; then
            [[ "$OTA_TOOLS_URL" == https://* && "$OTA_TOOLS_SHA" =~ ^[a-fA-F0-9]{64}$ ]]
            curl --fail --location --proto '=https' --proto-redir '=https' --retry 2 "$OTA_TOOLS_URL" -o "$RUNNER_TEMP/luna-otatools.zip"
            printf '%s  %s\n' "$OTA_TOOLS_SHA" "$RUNNER_TEMP/luna-otatools.zip" | sha256sum -c -
            mkdir -p "$RUNNER_TEMP/luna-otatools"
            unzip -q "$RUNNER_TEMP/luna-otatools.zip" -d "$RUNNER_TEMP/luna-otatools"
            rm "$RUNNER_TEMP/luna-otatools.zip"
            test -x "$RUNNER_TEMP/luna-otatools/bin/checkvintf"
            echo "$RUNNER_TEMP/luna-otatools/bin" >> "$GITHUB_PATH"
            echo "LD_LIBRARY_PATH=$RUNNER_TEMP/luna-otatools/lib64:$RUNNER_TEMP/luna-otatools/lib" >> "$GITHUB_ENV"
          fi
          if [[ "${{ inputs.preflight_only }}" != true ]]; then
            : "${LUNA_UPDATER_KEYSTORE_B64:?Persistent updater key required}"
            : "${LUNA_UPDATER_KEY_PASSWORD:?Persistent updater password required}"
            : "${LUNA_OTA_PUBLIC_KEY_B64:?Separate OTA public key required}"
            test -x "$RUNNER_TEMP/luna-otatools/bin/checkvintf"
          fi
      - name: Build and verify mandatory LUNA Update Center first''')
    sub('private static final String VERSION="2.0.0", BUILD="R32", PUB="@@PUBLIC_KEY@@";','private static final String VERSION="2.0.0", BUILD="R33", PUB="@@PUBLIC_KEY@@";')
    sub('private static final int SEQUENCE=300;','private static final int SEQUENCE=301;')
    sub('android:versionCode="209"','android:versionCode="210"')
    sub('private Button check,download,remove;','private Button check,download,remove,export;')
    sub('remove=button(actions,"İndirilen paketi sil");','export=button(actions,"Doğrulanmış ZIP dosyasını dışa aktar");remove=button(actions,"İndirilen paketi sil");')
    sub('              refresh();\n            }\n            private int dp', '''              export.setOnClickListener(v->{Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("application/zip");i.putExtra(Intent.EXTRA_TITLE,"LUNA-update.zip");startActivityForResult(i,33);});
              refresh();
            }
            @Override protected void onActivityResult(int request,int result,Intent data){
              super.onActivityResult(request,result,data);
              if(request!=33||result!=RESULT_OK||data==null||data.getData()==null)return;
              final android.net.Uri uri=data.getData();
              job("Doğrulanmış ZIP dışa aktarılıyor…",()->{
                JSONObject r=verify(signedPayload,signedSignature);
                File src=new File(getFilesDir(),"luna-update.zip");
                need(src.isFile()&&src.length()==r.getLong("bytes")&&digest(src).equals(r.getString("sha256")),"Yerel paket doğrulanamadı");
                try(InputStream in=new FileInputStream(src);OutputStream out=getContentResolver().openOutputStream(uri,"wt")){
                  need(out!=null,"Hedef dosya açılamadı");byte[] buf=new byte[65536];int n;while((n=in.read(buf))!=-1)out.write(buf,0,n);out.flush();
                }
                MessageDigest md=MessageDigest.getInstance("SHA-256");
                try(InputStream in=getContentResolver().openInputStream(uri)){
                  need(in!=null,"Hedef yeniden okunamadı");byte[] buf=new byte[65536];int n;while((n=in.read(buf))!=-1)md.update(buf,0,n);
                }
                StringBuilder hex=new StringBuilder();for(byte b:md.digest())hex.append(String.format(java.util.Locale.ROOT,"%02x",b&255));
                need(hex.toString().equals(r.getString("sha256")),"Dışa aktarılan ZIP SHA256 uyuşmuyor");
                say("ZIP dışa aktarıldı ve doğrulandı. Otomatik kurulum kapalı.");
              });
            }
            private int dp''')
    sub('remove.setEnabled(!busy);}','remove.setEnabled(!busy);export.setEnabled(!busy&&release!=null&&downloaded!=null&&downloaded.isFile());}')
    sub('private void loadRelease(String u)throws Exception{','private void loadRelease(String u)throws Exception{downloaded=null;')
    sub("'build':'R32','signing_mode'","'build':'R33','signing_mode'")
    sub('ro.luna.build=R32','ro.luna.build=R33')
    sub('           tree=ET.fromstring(raw);need(changes.get',r'''           disabled_ai={}
           for tag in ['SEC_FLOATING_FEATURE_GENAI_SUPPORT_OBJECT_ERASER','SEC_FLOATING_FEATURE_GENAI_SUPPORT_REFLECTION_ERASER','SEC_FLOATING_FEATURE_GENAI_SUPPORT_SHADOW_ERASER','SEC_FLOATING_FEATURE_GENAI_SUPPORT_SMART_LASSO','SEC_FLOATING_FEATURE_GENAI_SUPPORT_SPOT_FIXER','SEC_FLOATING_FEATURE_GENAI_SUPPORT_STYLE_TRANSFER']:
            raw,n=re.subn(r'(<'+tag+r'>)TRUE(</'+tag+r'>)',lambda m:m[1]+'FALSE'+m[2],raw,flags=re.I);need(n<=1,'Duplicate AI flag '+tag)
            if n:disabled_ai[tag]='FALSE'
           report['r33_ai_flags']={'disabled':disabled_ai,'runtime_verified':False,'note':'Feature flags only; camera and gallery shared packages retained.'}
           tree=ET.fromstring(raw);need(changes.get''')
    sub('sudo apt-get install -y python3-pil','sudo apt-get install -y secilc python3-pil')
    sub('           for name,path in mounts.items():',"           if not mounts['system_ext'].is_dir():mounts['system_ext']=sysroot/'system_ext'\n           for name,path in mounts.items():")
    sub('            "$LUNA_PY" "$LUNA_CODE/r32_audit.py" final "$STOCK_FW" "$SOURCE_FW" "$WORKSPACE" || return 1', '''            "$LUNA_PY" "$LUNA_CODE/r32_audit.py" final "$STOCK_FW" "$SOURCE_FW" "$WORKSPACE" || return 1
            "$LUNA_PY" "$LUNA_CODE/r33_policy.py" "$STOCK_FW" "$WORKSPACE" || return 1
            "$LUNA_PY" -c 'import os,json;from pathlib import Path;p=Path(os.environ["LUNA_RESULT"]);v=json.loads((p/"r32-checkvintf.json").read_text());s=json.loads((p/"r33-selinux.json").read_text());assert v["status"]=="HOST_CHECK_PASSED" and s["stock"]["exit"]==0 and s["candidate"]["exit"]==0, "VINTF or strict SELinux gate failed; no repack"' || return 1''')
    sub('      - name: Validate modules and generate LUNA animations',r'''      - name: Write R3.3 strict SELinux compile gate
        run: |
          cat > "$LUNA_CODE/r33_policy.py" <<'LUNA_R33_POLICY'
          import os,sys,json,subprocess,tempfile,struct
          from pathlib import Path
          def compile_policy(root):
           sy=root/'system/system' if (root/'system/system').is_dir() else root/'system'
           ve=root/'vendor/etc/selinux';sp=sy/'etc/selinux'
           version=(ve/'plat_sepolicy_vers.txt').read_text().strip()
           if not version or any(x not in '0123456789.' for x in version):raise ValueError('Bad platform policy version')
           args=[sp/'plat_sepolicy.cil',sp/'mapping'/f'{version}.cil']
           compat=sp/'mapping'/f'{version}.compat.cil'
           if compat.is_file():args.append(compat)
           for name in ('system_ext','product'):
            base=root/name if (root/name).is_dir() else sy/name
            p=base/'etc/selinux'
            for f in (p/f'{name}_sepolicy.cil',p/'mapping'/f'{version}.cil',p/'mapping'/f'{version}.compat.cil'):
             if f.is_file():args.append(f)
           args += [ve/'plat_pub_versioned.cil',ve/'vendor_sepolicy.cil']
           odm=root/'odm/etc/selinux/odm_sepolicy.cil'
           if odm.is_file():args.append(odm)
           missing=[str(p) for p in args if not p.is_file()]
           if missing:return {'exit':-1,'missing':missing}
           pre=next((p for p in (root/'odm/etc/selinux/precompiled_sepolicy',ve/'precompiled_sepolicy') if p.is_file()),None)
           if pre is None:return {'exit':-1,'error':'Stock precompiled policy unavailable'}
           with pre.open('rb') as f:
            magic,n=struct.unpack('<II',f.read(8))
            if magic!=0xf97cff8c or n>128:return {'exit':-1,'error':'Unexpected SELinux binary header'}
            f.read(n);pv=struct.unpack('<I',f.read(4))[0]
           if not 15<=pv<=40:return {'exit':-1,'error':'Unexpected policy version'}
           with tempfile.TemporaryDirectory() as td:
            c=subprocess.run(['secilc','-m','-M','true','-G','-c',str(pv),'-o',td+'/policy','-f',td+'/contexts',*map(str,args)],capture_output=True,text=True,timeout=180)
            return {'exit':c.returncode,'platform_version':version,'policy_version':pv,'inputs':[str(p.relative_to(root)) for p in args],'stdout':c.stdout[-16000:],'stderr':c.stderr[-32000:]}
          result={'runtime_verified':False,'neverallow_disabled':False}
          for label,root in zip(('stock','candidate'),map(Path,sys.argv[1:])):
           try:result[label]=compile_policy(root)
           except Exception as e:result[label]={'exit':-1,'error':str(e)}
          (Path(os.environ['LUNA_RESULT'])/'r33-selinux.json').write_text(json.dumps(result,indent=2)+'\n')
          print(json.dumps(result,indent=2))
          LUNA_R33_POLICY
      - name: Validate modules and generate LUNA animations''')
    sub('LUNA85-S24FE-R32-INTEGRATED-NOT-FLASHABLE','LUNA85-S24FE-R33-INTEGRATED-NOT-FLASHABLE')
    sub('LUNA85-S24FE-R32-ENGINEERING-NOT-FLASHABLE.img.gz','LUNA85-S24FE-R33-ENGINEERING-NOT-FLASHABLE.img.gz')
    sub('"build":"R32"}','"build":"R33"}')
    sub('      - name: Optional private GoFile engineering archive\n        if: ${{ success() && inputs.upload_candidate && !inputs.audit_only }}','      - name: Optional private GoFile engineering archive\n        if: ${{ success() && !inputs.preflight_only && inputs.upload_candidate && !inputs.audit_only }}')
    for n in ['Install pinned tools and free space','Create module directories','Write luna engine py','Write luna85 ssrm py','Append SSRM planner and regressions','Write prepare py','Write intake py','Write capabilities py','Write animations py','Write R3.2 compatibility audit','Write R3.2 targeted remediation','Write finalize py','Write image gate py','Write stock sunlight calibration py','Write minimum brightness py','Write luna hooks sh','Write R3.3 strict SELinux compile gate','Validate modules and generate LUNA animations','Fetch and adapt pinned ReCoreUI engine','Preflight exact APK alignment path before firmware downloads','Build verified two-firmware engineering candidate']:
        sub('      - name: '+n+'\n','      - name: '+n+'\n        if: ${{ !inputs.preflight_only }}\n')
    return s

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source',nargs='?');ap.add_argument('-o','--output',default='luna85-s24fe-r33-qualification.yml');args=ap.parse_args()
    if args.source: src=pathlib.Path(args.source)
    else:
        matches=list(pathlib.Path.cwd().glob('luna85-s24fe-r32-zipalign-preflight*.yml'))
        if not matches:
            try:
                from google.colab import files
                print('R3.2 workflow YML dosyasını seçin (sonuç ZIP değil).')
                uploaded=files.upload();matches=[pathlib.Path(n) for n in uploaded if n.endswith('.yml')]
            except ImportError: pass
        if len(matches)!=1: ap.error('Provide exactly one R3.2 workflow YML as source')
        src=matches[0]
    output=pathlib.Path(args.output)
    if output.resolve()==src.resolve():raise ValueError('Refusing to overwrite original')
    if output.exists():raise FileExistsError(output)
    result=generate(src.read_text(encoding='utf-8'))
    # Validate YAML and expected workflow structure when PyYAML is available.
    try:
        import yaml
        doc=yaml.safe_load(result);assert doc['jobs']['build']['steps'][-1]['uses']=='actions/upload-artifact@v4'
    except ImportError: print('PyYAML unavailable; YAML parse skipped',file=sys.stderr)
    output.write_text(result,encoding='utf-8');print('Generated:',output,'(NOT FLASHABLE; no GitHub changes)')
    try:
        from google.colab import files
        files.download(str(output))
    except ImportError: pass
if __name__=='__main__':main()
