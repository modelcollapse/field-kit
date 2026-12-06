"""Remove inherited document and URL handler claims from a staged standalone,
and give it its own creator code.

Max saves patches with the Finder creator code 'max2'. A standalone that keeps
Max's 'max2' signature can be chosen by macOS to open those patches, so new
patches open in Field Kit instead of Max."""
import argparse
from pathlib import Path
import plistlib

HANDLER_KEYS = ('CFBundleDocumentTypes', 'CFBundleURLTypes')
APP_CODE = 'FKit'


def strip_handlers(path):
    path = Path(path)
    metadata = plistlib.loads(path.read_bytes())
    removed = [key for key in HANDLER_KEYS if key in metadata]
    for key in HANDLER_KEYS:
        metadata.pop(key, None)
    metadata['CFBundleSignature'] = APP_CODE
    path.write_bytes(plistlib.dumps(metadata, sort_keys=False))
    pkginfo = path.parent / 'PkgInfo'
    if pkginfo.exists():
        pkginfo.write_bytes(pkginfo.read_bytes()[:4] + APP_CODE.encode('mac_roman'))
    return removed


def verify_handlers_absent(path):
    metadata = plistlib.loads(Path(path).read_bytes())
    present = [key for key in HANDLER_KEYS if key in metadata]
    if present:
        raise ValueError('Unexpected standalone handler declarations: ' + ', '.join(present))
    if metadata.get('CFBundleSignature') != APP_CODE:
        raise ValueError('Standalone creator code is not ' + APP_CODE)
    pkginfo = Path(path).parent / 'PkgInfo'
    if pkginfo.exists() and pkginfo.read_bytes()[4:8] != APP_CODE.encode('mac_roman'):
        raise ValueError('PkgInfo creator is not ' + APP_CODE)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plist', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        verify_handlers_absent(args.plist)
        print('Verified no document or URL handler declarations; creator code ' + APP_CODE)
    else:
        print('Removed handler declarations: ' + ', '.join(strip_handlers(args.plist)))
