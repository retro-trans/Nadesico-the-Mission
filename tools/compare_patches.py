"""Compare reconstructed file contents across two local Dreamcast patches."""
import hashlib
import sys
import tempfile
import zipfile
from pathlib import Path

from build import get, out, pyxdelta, work


def inventory(version):
    patch = out / f'Nadesico-English-{version}.dcp'
    with patch.open('rb') as stream:
        print(version, patch.stat().st_size, hashlib.file_digest(stream, 'sha256').hexdigest())
    files = {}
    with zipfile.ZipFile(patch) as archive, tempfile.TemporaryDirectory(dir=work/'source') as tmp:
        clean, delta, result = (Path(tmp)/name for name in ('clean', 'delta', 'result'))
        for key in archive.namelist():
            assert key.endswith('.xdelta') and key not in files
            clean.write_bytes(get('/' + key[:-7]))
            delta.write_bytes(archive.read(key))
            if not pyxdelta.decode(str(clean), str(delta), str(result)):
                raise ValueError(key)
            with result.open('rb') as stream:
                files[key] = hashlib.file_digest(stream, 'sha256').digest()
            result.unlink()
    print(len(files), 'files')
    return files


if __name__ == '__main__':
    before, after = map(inventory, sys.argv[1:])
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) != after.get(name):
            print('added' if name not in before else 'removed' if name not in after else 'changed', name[:-7])
