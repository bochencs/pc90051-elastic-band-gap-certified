import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('official',type=Path)
    parser.add_argument('names',nargs='*')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    official = args.official.resolve()
    baseline = json.loads((root/'receipts/small.json').read_text())['verifier_environment']
    sources = {official/'verifier'/name:digest for name,digest in baseline['python_sources'].items()}
    sources[official/'native/inertia.rs'] = baseline['native_source_sha256']
    for path,digest in sources.items():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise SystemExit('Unexpected official source: '+path.name)
    if not (official/'verifier/inertia_native').is_file():
        raise SystemExit('Build the official accelerator first.')
    for name in args.names or json.loads((root/'cases.json').read_text()):
        case = json.loads((root/'cases.json').read_text())[name]
        expected = json.loads((root/'receipts'/case['receipt']).read_text())
        command = [sys.executable,official/'verifier/check.py',root/'method/assets'/name,
                   '--instance',official/'instances'/(case['instance']+'.json'),*case['options']]
        run = subprocess.run(command,capture_output=True,text=True)
        print(run.stdout,end='',flush=True)
        if run.returncode or run.stderr:
            raise SystemExit(run.stderr or 'Checker did not accept '+name)
        result = json.loads(run.stdout)
        for key in ('input_sha256','relative_gap','omega_interval','band_count','model','claim'):
            if result.get(key)!=expected.get(key) or result.get('valid') is not True:
                raise SystemExit('Receipt mismatch: '+key)


if __name__ == '__main__':
    main()
