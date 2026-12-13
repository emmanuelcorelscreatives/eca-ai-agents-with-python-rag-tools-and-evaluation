"""Read exact synthetic bytes, classify extraction outcomes, and stage reviewed inputs."""
from collections import Counter
from importlib import import_module
from io import BytesIO
import json
from pathlib import Path
import re

from .samples import digest


MAX_BYTES = 64 * 1024


def text_passages(text, markdown):
    heading = None
    result = []
    for number, line in enumerate(text.splitlines(), 1):
        if markdown and (match := re.fullmatch(r'#{1,6}\s+(\S.*)', line)):
            heading = match.group(1)
        elif line.strip():
            result.append({'heading': heading, 'line_start': number, 'line_end': number, 'text': line})
    return result


def extract(data, suffix, review_layout=False, pdf_backend=None):
    if suffix in {'.txt', '.md'}:
        try:
            passages = text_passages(data.decode('utf-8'), suffix == '.md')
        except UnicodeDecodeError:
            return 'failed', 'text_decoding_failed', []
        return ('ok', '', passages) if passages else ('review', 'no_extractable_text', [])
    if suffix != '.pdf':
        return 'unsupported', 'unsupported_format', []
    if pdf_backend is None:
        return 'unavailable', 'pdf_backend_not_enabled', []
    try:
        reader = pdf_backend.PdfReader(BytesIO(data), strict=True)
        if reader.is_encrypted:
            return 'unsupported', 'encrypted_pdf', []
        if len(reader.pages) > 10:
            return 'unsupported', 'page_limit', []
        pages = [page.extract_text() or '' for page in reader.pages]
    except (pdf_backend.errors.PyPdfError, OSError, ValueError):
        return 'failed', 'file_or_pdf_read_failed', []
    passages = [{'page': n, 'text': text} for n, text in enumerate(pages, 1) if text.strip()]
    if not pages or any(not text.strip() for text in pages):
        return 'review', 'no_extractable_text_on_page', passages
    if review_layout:
        return 'review', 'known_table_check_layout', passages
    return 'ok', '', passages


def read_small(path):
    if path.is_symlink() or not path.is_file():
        raise OSError('not a plain file')
    with path.open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('fixture file too large')
    return data


def build(root, *, enable_pdf=False):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('expected plain corpus directory')
    backend = import_module('pypdf') if enable_pdf else None
    manifest = json.loads(read_small(root / 'manifest.json'))
    if not isinstance(manifest, list) or not manifest or len(manifest) > 20:
        raise ValueError('invalid manifest batch size')
    seen_ids, seen_paths = set(), set()
    validated = []
    for row in manifest:
        if not isinstance(row, dict):
            raise ValueError('invalid manifest entry')
        name, source = row.get('path'), row.get('source_id')
        audiences = row.get('audiences')
        if (not isinstance(name, str) or not re.fullmatch(r'[a-z][a-z0-9-]*\.[a-z0-9]+', name)
                or not isinstance(source, str) or not re.fullmatch(r'[a-z][a-z0-9-]*', source)
                or source in seen_ids or name in seen_paths
                or not all(isinstance(row.get(k), str) and row[k] for k in ('version', 'owner', 'effective_date'))
                or row.get('classification') not in ('internal', 'restricted')
                or not isinstance(audiences, list) or not audiences
                or any(a not in ('staff', 'security') for a in audiences)
                or (row['classification'] == 'restricted' and audiences != ['security'])
                or type(row.get('review_layout')) is not bool
                or not isinstance(row.get('sha256'), str) or not re.fullmatch(r'[a-f0-9]{64}', row['sha256'])):
            raise ValueError('invalid or duplicate manifest entry')
        seen_ids.add(source)
        seen_paths.add(name)
        validated.append(row)
    rows = []
    for row in validated:
        name = row['path']
        metadata = {k: row[k] for k in ('source_id', 'version', 'path', 'owner', 'effective_date',
                                       'classification', 'audiences', 'sha256')}
        try:
            data = read_small(root / name)
        except (OSError, ValueError):
            status, reason, passages = 'failed', 'source_read_failed', []
        else:
            if digest(data) != row['sha256']:
                status, reason, passages = 'failed', 'source_hash_mismatch', []
            else:
                status, reason, passages = extract(data, Path(name).suffix, row['review_layout'], backend)
        rows.append({**metadata, 'status': status, 'reason': reason,
                     'passages': passages, 'ingestion_eligible': status == 'ok'})
    return {'profile': 'versioned-ingestion-v1', 'pdf_mode': 'pypdf' if backend else 'disabled',
            'counts': dict(Counter(r['status'] for r in rows)), 'records': rows}
