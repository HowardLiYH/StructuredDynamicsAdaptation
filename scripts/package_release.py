"""Archive local source freezes and export a public package; no scientific execution.

Run once with a new destination. Routine packaging is covered by the declared
allowance. Numeric artifacts and source blobs are copied without modification.
"""
import hashlib,json,pathlib,re,shutil,subprocess,sys

root=pathlib.Path(__file__).resolve().parents[1]
destination=pathlib.Path(sys.argv[1]).resolve()
if destination.exists():raise SystemExit('Use a new release directory; never overwrite evidence.')
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
def digest(data):return hashlib.sha256(data).hexdigest()

archive=root/'provenance/source_versions';archive.mkdir(parents=True,exist_ok=True)
versions=[]
for ref in ['77e0af4','e59fc03','10d921e']:
    commit,tree,author_time,commit_time=git('show','-s','--format=%H%n%T%n%aI%n%cI',ref).decode().strip().splitlines()
    files=git('ls-tree','-r','--name-only',commit,'src','tests','configs','protocols','scripts/charge.py').decode().splitlines()
    records={}
    for name in files:
        data=git('show',commit+':'+name);out=archive/ref/name
        out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data);records[name]=digest(data)
    versions.append({'local_commit':commit,'tree':tree,'local_author_time':author_time,
      'local_commit_time':commit_time,'files':records})
(archive/'index.json').write_text(json.dumps(versions,indent=2)+'\n')

# Match the primary recorded run against archived blobs, rather than assuming it.
manifest=json.loads((root/'results/C2/linear_verified/manifest.json').read_text())
checks={name:sha==versions[-1]['files'].get(name) for name,sha in manifest['sources'].items()}
if not all(checks.values()):raise SystemExit('Primary linear source snapshot mismatch: '+str(checks))
(root/'provenance/source_audit.json').write_text(json.dumps({
 'primary_linear_recorded_source_hashes_match_10d921e':checks,
 'frozen_config_matches':digest((root/'configs/development.json').read_bytes())==manifest['config_sha256'],
 'frozen_protocol_matches':digest((root/'protocols/C2_development.md').read_bytes())==manifest['protocol_sha256'],
 'physical_source_limitation':'Adapter frozen in e59fc03; physical run saved upstream simulator/config hashes, not its adapter source hash. Final adapter differs by allocation instrumentation and safe output-path controls only. No independently timestamped exact execution source claim.',
 'diagnostic_limit':'Intermediate uncommitted resource-audit runner revisions were not all snapshotted; their outputs, commands, source hashes where recorded, and charges are preserved.'},indent=2)+'\n')
(root/'provenance/README.md').write_text('''# Source and publication provenance

`source_versions/index.json` gives full local commit/tree IDs, local timestamps
and SHA-256 hashes. Files beneath each revision are exact Git blobs, including
the prospective config/protocol and classical code. These local timestamps are
provenance, **not independent timestamped preregistration**. The public release
has its own Git history and commit identifier.

The primary corrected linear manifest matches all source blobs in `10d921e`;
`source_audit.json` records the check. Final linear code only adds a safe separate
output destination. The original freeze is `77e0af4`, and the physical contract
freeze is `e59fc03`.

The physical run recorded its upstream Gymnasium source/config checksums but did
not save the adapter's own source checksum. Its final adapter adds allocation
instrumentation and safe output-path controls to the frozen scientific rules.
Intermediate uncommitted diagnostic runner versions were not all snapshotted.
These are explicit provenance limitations. They do not create fresh independent
evidence or justify an exact execution-source claim beyond the recorded hashes.

Public logs/manifests replace machine-specific home prefixes. The transformation
record gives original and public hashes; all numeric data, source/config files,
checkpoints, failed logs and figures are retained. Dependencies, caches and private
Git metadata are excluded. Original logs/history remain in the isolated local
workspace. `../artifact_manifest.json` hashes every public file except itself and
Git internals. This export does not add a license to third-party source material.
''')

files=sorted(set(git('ls-files','-c','-o','--exclude-standard').decode().splitlines()))
destination.mkdir()
transform=[]
for name in files:
    source=root/name
    if not source.is_file() or name=='artifact_manifest.json':continue
    data=source.read_bytes();public=data
    if source.suffix in {'.log','.json','.jsonl'}:
        try:
            body=data.decode('utf-8')
            public=re.sub(r'/Users/[^/\s"\x27]+','<USER_HOME>',body).encode('utf-8')
        except UnicodeDecodeError:pass
    out=destination/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(public)
    if public!=data:transform.append({'path':name,'original_sha256':digest(data),'public_sha256':digest(public),
       'change':'machine-specific home prefix redacted; no numerical fields changed'})
(destination/'provenance/public_transformations.json').write_text(json.dumps(transform,indent=2)+'\n')
records={str(p.relative_to(destination)):digest(p.read_bytes()) for p in sorted(destination.rglob('*')) if p.is_file()}
(destination/'artifact_manifest.json').write_text(json.dumps({'algorithm':'SHA-256','scope':'all public files except this manifest and Git internals','files':records},indent=2)+'\n')
print(json.dumps({'files':len(records)+1,'redacted_files':len(transform),'destination':str(destination),'source_hash_checks':checks}))
