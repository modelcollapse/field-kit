"""Staging removes app file associations and sets Field Kit's own creator code,
without changing unrelated app metadata."""
from pathlib import Path
import plistlib
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from standalone_metadata import APP_CODE, strip_handlers, verify_handlers_absent

with tempfile.TemporaryDirectory(prefix='field-kit-metadata.') as folder:
    path = Path(folder) / 'Info.plist'
    (Path(folder) / 'PkgInfo').write_bytes(b'iLaX????')
    retained = {'CFBundleIdentifier': 'audio.poeticstate.fieldkit',
                'CFBundleShortVersionString': '0.8.27', 'CFBundleIconFile': 'FieldKit.icns',
                'NSMicrophoneUsageDescription': 'Field Kit uses audio input to record samples.'}
    metadata = dict(retained, CFBundleDocumentTypes=[
        {'CFBundleTypeExtensions': ['maxpat', 'json', 'js', 'pdf', 'wav'], 'CFBundleTypeRole': 'Editor'}],
        CFBundleURLTypes=[{'CFBundleURLSchemes': ['max', 'file']}], CFBundleSignature='max2')
    path.write_bytes(plistlib.dumps(metadata))
    try:
        verify_handlers_absent(path)
        raise AssertionError('Unstripped handler claims were not rejected')
    except ValueError:
        pass
    assert set(strip_handlers(path)) == {'CFBundleDocumentTypes', 'CFBundleURLTypes'}
    assert plistlib.loads(path.read_bytes()) == dict(retained, CFBundleSignature=APP_CODE)
    assert (Path(folder) / 'PkgInfo').read_bytes() == b'iLaXFKit'
    verify_handlers_absent(path)
    assert strip_handlers(path) == []
    assert plistlib.loads(path.read_bytes()) == dict(retained, CFBundleSignature=APP_CODE)
    assert APP_CODE.lower() != 'max2'
print('Standalone metadata: 7 checks passed')
