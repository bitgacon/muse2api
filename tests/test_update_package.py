"""Update archive includes the frozen runtime and excludes private state."""
from pathlib import Path
import tempfile,sys,zipfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from package_update import package_update
with tempfile.TemporaryDirectory(dir=ROOT/'work') as tmp:
 p=Path(tmp);portable=p/'portable';release=p/'release';release.mkdir();portable.mkdir()
 (portable/'_internal').mkdir();(portable/'_internal'/'engine.bin').write_bytes(b'new runtime')
 (portable/'Muse2API_Studio.exe').write_bytes(b'new exe')
 (portable/'.env').write_text('PRIVATE_KEY=fixture')
 (portable/'data').mkdir();(portable/'data'/'accounts.json').write_text('private fixture')
 archive=package_update(portable,release,'fixture')
 with zipfile.ZipFile(archive) as z:
  names=z.namelist();assert any(x.endswith('/payload/_internal/engine.bin') for x in names)
  assert not any('/payload/data/' in x or x.endswith('/.env') for x in names)
  assert any(x.endswith('/CAP_NHAT.bat') for x in names)
 assert (portable/'.env').read_text()=='PRIVATE_KEY=fixture'
print('PASS update ZIP: EXE/runtime/scripts included; credentials and all data excluded')
