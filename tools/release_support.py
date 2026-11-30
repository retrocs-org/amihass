"""Local, deterministic source selection and stored LHA packaging for releases."""
import hashlib
import json
import os
import re
import struct
try:
    from lh5 import compress as lh5_compress, decompress as lh5_decompress
except ImportError:  # imported as a package module
    from .lh5 import compress as lh5_compress, decompress as lh5_decompress
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path

class ReleaseError(RuntimeError):
    pass

SKIP_DIRS = {'.git', '.svn', 'build', 'dist', 'outputs', 'work', '__pycache__',
             '.pytest_cache', '.agents', '.codex'}
SKIP_SUFFIXES = {'.o', '.asm', '.pyc', '.swp', '.zip', '.lha', '.uaem', '.log'}
GENERATED = {'BUILD-PROVENANCE.json', 'RELEASE-BUILD.json', '.DS_Store', 'AGENTS.md', 'local.mk'}

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def canonical(data):
    return (json.dumps(data, sort_keys=True, indent=2) + '\n').encode()

def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or path.parent.is_symlink():
        raise ReleaseError('Refusing linked release metadata')
    temp = path.with_name(path.name + '.new')
    with temp.open('xb') as stream:
        stream.write(canonical(data))
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)

def binaries(root):
    from inventory import BINARIES
    return set(BINARIES)

def version(root):
    values=dict(line.split('=',1) for line in (root/'VERSION').read_text().splitlines() if '=' in line)
    result=values.get('VERSION','')
    if result not in ('0.1', '0.2', '0.3', '0.4'):raise ReleaseError('App version remains pinned to 0.4 until the maintainer requests a change')
    return result

def source_files(root):
    excluded = binaries(root)
    files = {}
    for base, dirs, names in os.walk(root, followlinks=False):
        relbase = Path(base).relative_to(root)
        for name in list(dirs):
            path = Path(base) / name
            if name in SKIP_DIRS or (name.startswith('.') and name not in {'.github', '.gitlab'}):
                dirs.remove(name)
            elif path.is_symlink():
                raise ReleaseError('Linked source directory: ' + str(path.relative_to(root)))
        for name in sorted(names):
            path = Path(base) / name
            rel = (relbase / name).as_posix()
            if name in SKIP_DIRS or rel in excluded or name in GENERATED or path.suffix.lower() in SKIP_SUFFIXES:
                continue
            if name.startswith('.env') or path.suffix.lower() in {'.pem', '.key', '.p12', '.pfx'} or name in {'.netrc', '.npmrc', '.pypirc', '.git-credentials', 'id_rsa', 'id_ed25519', 'credentials', 'release-config.json'}:
                # Only the committed placeholder example belongs in the source archive.
                if rel != 'examples/release-config.json':
                    raise ReleaseError('Private/configuration file outside work/: ' + rel)
            if path.is_symlink() or not path.is_file():
                raise ReleaseError('Not an ordinary source file: ' + rel)
            files[rel] = {'sha256': sha(path), 'executable': bool(path.stat().st_mode & 0o111)}
    for required in ('VERSION', 'LICENSE', 'README.MD', 'Makefile', 'src/main.c',
                     'tools/release.py', 'public-web/index.php', 'public-web/inc/releases.php', 'SDK/README.MD'):
        if required not in files:
            raise ReleaseError('Missing source input: ' + required)
    return dict(sorted(files.items()))

def fingerprint(files):
    return hashlib.sha256(canonical(files)).hexdigest()

def archive_timestamp():
    epoch = time.time()
    stamp = time.localtime(epoch)[:6]
    if not 1980 <= stamp[0] <= 2107:
        raise ReleaseError('System clock is outside the archive date range')
    return epoch, stamp

def zip_write(path, entries):
    _, stamp = archive_timestamp()
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data, executable in sorted(entries):
            info = zipfile.ZipInfo(name, stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = (0o100755 if executable else 0o100644) << 16
            archive.writestr(info, data)

def verify_zip(path, expected):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected) or archive.testzip():
            raise ReleaseError('Unexpected ZIP inventory: ' + path.name)
        for name, data in expected.items():
            if archive.read(name) != data:
                raise ReleaseError('Changed ZIP member: ' + name)

def sdk_entries(root):
    from inventory import sdk_inventory
    top='AmiHASS-SDK/'
    return [(top+name,(root/source).read_bytes(),source=='AmiHASSExample')
            for name,source in sorted(sdk_inventory(root).items())]

def runtime_files(root):
    from inventory import runtime_inventory
    return sorted(runtime_inventory(root))

def runtime_entries(root):
    from inventory import runtime_inventory
    result={'AmiHASS/'+name:(root/source).read_bytes() for name,source in runtime_inventory(root).items()}
    result['AmiHASS.info']=(root/'AmiHASS.drawer.info').read_bytes()
    return result

def crc16(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xa001 if crc & 1 else 0)
    return crc

def lha_environment():
    return {key:value for key,value in os.environ.items()
            if not key.upper().endswith(('_TOKEN','_PASSWORD','_SECRET'))}

def lha_portable_paths(path):
    """Normalize level-0 names for Amiga OLHa without touching packed data."""
    raw=bytearray(path.read_bytes());offset=0;changed=False
    while True:
        if offset>=len(raw):raise ReleaseError('Truncated LHA')
        size=raw[offset]
        if not size:
            if offset+1!=len(raw):raise ReleaseError('Trailing LHA data')
            break
        end=offset+2+size
        if end>len(raw):raise ReleaseError('Truncated LHA header')
        body=bytearray(raw[offset+2:end])
        if len(body)<22 or sum(body)&255!=raw[offset+1] or body[18]!=0 or body[:5] not in (b'-lh0-',b'-lh5-') or len(body)!=22+body[19]:
            raise ReleaseError('Unexpected LHA header for path normalization')
        packed=struct.unpack_from('<I',body,5)[0]
        if packed>64*1024*1024 or end+packed>=len(raw):raise ReleaseError('Truncated or oversized LHA member')
        name=bytes(body[20:20+body[19]])
        portable=name.replace(b'\xff',b'/').replace(b'\\',b'/')
        if portable!=name:
            body[20:20+body[19]]=portable;raw[offset+2:end]=body;raw[offset+1]=sum(body)&255;changed=True
        offset=end+packed
    if changed:path.write_bytes(raw)

def lha_write(path, entries, tool=None):
    """LHA level 0 members: -lh5- (built-in compressor) or -lh0- when that is
    not smaller. No external archiver required; with `tool`, it is used."""
    epoch, stamp = archive_timestamp()
    year, month, day, hour, minute, second = stamp
    dos_time = ((year-1980)<<25) | (month<<21) | (day<<16) | (hour<<11) | (minute<<5) | (second//2)
    if tool:
        with tempfile.TemporaryDirectory(dir=path.parent) as directory:
            stage=Path(directory)
            for name,data in entries.items():
                target=stage/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
                os.utime(target,(epoch,epoch))
            result=subprocess.run([tool,'ao5g0q2',str(path.resolve()),*sorted(entries)],cwd=stage,capture_output=True,env=lha_environment())
            if result.returncode:
                raise ReleaseError('LHA compression failed')
        lha_portable_paths(path)
        return
    with path.open('wb') as stream:
        for name, data in sorted(entries.items()):
            encoded = name.encode('ascii')
            if '\\' in name or not name or name.startswith('/') or '..' in name.split('/'):
                raise ReleaseError('Invalid LHA member path')
            if len(encoded) > 233 or len(data) > 0xffffffff:
                raise ReleaseError('LHA member exceeds level-0 limits')
            # Current local DOS timestamp. Attribute 0x20 is a regular file.
            packed = lh5_compress(data)
            method = b'-lh5-' if data and len(packed) < len(data) else b'-lh0-'
            if method == b'-lh0-':
                packed = data
            elif lh5_decompress(packed, len(data)) != data:
                raise ReleaseError('LHA compression self-check failed: ' + name)
            body = method + struct.pack('<III', len(packed), len(data), dos_time)
            body += bytes((0x20, 0, len(encoded))) + encoded + struct.pack('<H', crc16(data))
            stream.write(bytes((len(body), sum(body) & 255)) + body + packed)
        stream.write(b'\0')

def verify_lha(path, expected, tool=None, canonical_paths=False):
    """Check headers, CRCs, complete names and exact bytes, including EOF."""
    found = set()
    compressed = False
    with path.open('rb') as stream:
        while True:
            size = stream.read(1)
            if size == b'\0':
                if stream.read(1):
                    raise ReleaseError('Trailing LHA data')
                break
            if not size:
                raise ReleaseError('Truncated LHA')
            checksum = stream.read(1)
            body = stream.read(size[0])
            if len(checksum) != 1 or len(body) != size[0] or sum(body) & 255 != checksum[0] or len(body) < 22:
                raise ReleaseError('Invalid LHA header')
            packed, unpacked = struct.unpack_from('<II', body, 5)
            n = body[19]
            if body[:5] not in (b'-lh0-',b'-lh5-') or body[18] != 0 or len(body) != 22 + n or packed>64*1024*1024:
                raise ReleaseError('Unexpected LHA format')
            raw_name=body[20:20+n]
            if canonical_paths and (b'\xff' in raw_name or b'\\' in raw_name):
                raise ReleaseError('Non-portable LHA directory separator')
            name = raw_name.replace(b'\xff',b'/').decode('ascii').replace('\\', '/')
            if name in found or name not in expected or unpacked != len(expected[name]):
                raise ReleaseError('Unexpected LHA member: ' + name)
            data = stream.read(packed)
            if len(data)!=packed or crc16(expected[name]) != struct.unpack_from('<H', body, 20+n)[0]:
                raise ReleaseError('Changed LHA member: ' + name)
            if body[:5]==b'-lh0-':
                if data!=expected[name]:
                    raise ReleaseError('Changed stored LHA member')
            elif not tool:
                # The built-in -lh5- reader checks the bytes without an archiver.
                try:
                    if lh5_decompress(data, unpacked) != expected[name]:
                        raise ReleaseError('Changed compressed LHA member: ' + name)
                except (ValueError, IndexError):
                    raise ReleaseError('Damaged compressed LHA member: ' + name)
            else:
                compressed=True
            found.add(name)
    if found != set(expected):
        raise ReleaseError('Missing LHA members')

    if compressed:
        if not tool:
            raise ReleaseError('Compressed LHA verification requires the configured LHA reader')
        # Names, lengths, duplicates and checksums were checked before extraction.
        with tempfile.TemporaryDirectory() as directory:
            result=subprocess.run([tool,'xq2',str(path.resolve())],cwd=directory,capture_output=True,env=lha_environment())
            if result.returncode:
                raise ReleaseError('LHA extraction verification failed')
            actual={}
            for p in Path(directory).rglob('*'):
                if p.is_symlink():
                    raise ReleaseError('Unexpected LHA link')
                if p.is_file():
                    actual[p.relative_to(directory).as_posix()]=p.read_bytes()
            if actual!=expected:
                raise ReleaseError('Extracted LHA differs from runtime inputs')
