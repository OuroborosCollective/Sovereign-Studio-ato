"""Offline preparation only: no network, training, or MCP registration."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

MAX_BYTES = 1024 * 1024
MAX_CASES = 128
FIELDS = {'case_id', 'family', 'source_revision', 'evidence_url',
          'evidence_sha256', 'export_approved', 'prompt', 'answer'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n').encode('utf-8')


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def load(path):
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('input byte limit exceeded')
    rows = []
    for line in raw.decode('utf-8').splitlines():
        if not line.strip():
            continue
        row = json.loads(line, object_pairs_hook=unique_object)
        if not isinstance(row, dict) or set(row) != FIELDS or row['export_approved'] is not True:
            raise ValueError('exact schema and explicit export approval required')
        for key in FIELDS - {'export_approved'}:
            val = row[key]
            if not isinstance(val, str) or not val.strip() or len(val.encode('utf-8')) > 6000:
                raise ValueError('invalid text field: ' + key)
        for key, size in (('source_revision', 40), ('evidence_sha256', 64)):
            if not re.fullmatch('[0-9a-f]{%d}' % size, row[key]):
                raise ValueError('invalid hash field: ' + key)
        for key in ('case_id', 'family'):
            if not re.fullmatch('[A-Za-z0-9_.-]{1,80}', row[key]):
                raise ValueError('invalid identifier: ' + key)
        url = urlsplit(row['evidence_url'])
        if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query:
            raise ValueError('uncredentialed HTTPS evidence URL required')
        rows.append(row)
        if len(rows) > MAX_CASES:
            raise ValueError('case limit exceeded')
    if not rows:
        raise ValueError('each split must be nonempty')
    return raw, rows


def prepare(train, holdout, out=None):
    source = {'train': load(train), 'holdout': load(holdout)}
    all_rows = source['train'][1] + source['holdout'][1]
    if len(all_rows) > MAX_CASES:
        raise ValueError('total case limit exceeded')
    for values in ([r['case_id'].casefold() for r in all_rows],
                   [' '.join(r['prompt'].split()).casefold() for r in all_rows]):
        if len(set(values)) != len(values):
            raise ValueError('duplicate case or prompt')
    families = [{r['family'].casefold() for r in rows} for _, rows in source.values()]
    if families[0] & families[1]:
        raise ValueError('family overlap between train and holdout')
    outputs = {split + '.jsonl': b''.join(encode({'messages': [
        {'role': 'user', 'content': r['prompt']},
        {'role': 'assistant', 'content': r['answer']}]}) for r in rows)
        for split, (_, rows) in source.items()}
    manifest = {
        'schema': 'sovereign.neuro.offline-dataset.v1',
        'counts': {split: len(rows) for split, (_, rows) in source.items()},
        'input_sha256': {split: digest(raw) for split, (raw, _) in source.items()},
        'output_sha256': {name: digest(raw) for name, raw in outputs.items()},
        'source_evidence_independently_verified': False,
        'secret_free_guaranteed': False,
        'provenance_assertions': {split: [{k: r[k] for k in sorted(FIELDS - {'prompt', 'answer'})}
                                           for r in rows] for split, (_, rows) in source.items()},
    }
    if out is not None:
        out = Path(out)
        if out.exists() or out.is_symlink():
            raise ValueError('output directory already exists')
        out.mkdir(mode=0o700)
        for name, raw in {**outputs, 'manifest.json': encode(manifest)}.items():
            with (out / name).open('xb') as stream:
                stream.write(raw)
            (out / name).chmod(0o600)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--train', type=Path, required=True)
    parser.add_argument('--holdout', type=Path, required=True)
    parser.add_argument('--out', type=Path, help='Explicit new local directory; omit for read-only preflight')
    args = parser.parse_args()
    try:
        report = prepare(args.train, args.holdout, args.out)
    except (ValueError, OSError) as exc:
        parser.exit(2, f'Preparation failed: {type(exc).__name__}\n')
    print(json.dumps({k: report[k] for k in ('schema', 'counts', 'input_sha256', 'output_sha256',
                                           'source_evidence_independently_verified', 'secret_free_guaranteed')}, sort_keys=True))


if __name__ == '__main__':
    main()
