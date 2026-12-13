"""Generate only the fictional lesson 20 and 68 inputs, with pinned bytes."""
import hashlib
import json
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pdf(lines):
    # Lesson 20's small text-drawing fixture, also usable with no drawing commands.
    content = ''.join(f'BT /F1 12 Tf 72 {720-i*24} Td ({s}) Tj ET\n'
                      for i, s in enumerate(lines)).encode('ascii')
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>',
               b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
               b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] '
               b'/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
               f'<< /Length {len(content)} >>\nstream\n'.encode() + content + b'endstream']
    data = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f'{i} 0 obj\n'.encode() + obj + b'\nendobj\n')
    xref = len(data)
    data.extend(f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'.encode())
    for offset in offsets:
        data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
    return bytes(data)


def write_corpus(root, version):
    if type(version) is not int or version not in (1, 2):
        raise ValueError('fixture version must be 1 or 2')
    root = Path(root)
    root.mkdir(exist_ok=False)
    gate = 'North Gate' if version == 1 else 'South Gate'
    fixtures = [
        ('vpn.md', f'# VPN requests\nVPN requests go through {gate}.\n'.encode()),
        ('security.md', b'# VPN recovery\nThe VPN recovery key is kept in Vault Delta.\n'),
        ('guide.txt', b'Reset requests go through the help desk.\n'),
        ('handbook.md', b'# Account help\nAsk the help desk to review a locked account.\n'),
        ('bad-encoding.txt', b'Invalid UTF-8: \xff\n'),
        ('unsupported.docx', b'Synthetic unsupported-file placeholder'),
        ('broken.pdf', b'This is not a PDF'),
        ('policy.pdf', pdf(['VPN access requires manager approval.'])),
        ('table.pdf', pdf(['Plan        Limit', 'Basic       10'])),
        ('blank.pdf', pdf([])),
    ]
    manifest = []
    for name, data in fixtures:
        (root / name).write_bytes(data)
        restricted = name == 'security.md'
        edited = name == 'vpn.md'
        manifest.append({'source_id': 'vpn-policy' if edited else 'security-note' if restricted else Path(name).stem,
                         'version': str(version) if edited else '1', 'path': name,
                         'owner': 'Security' if restricted else 'Help Desk',
                         'effective_date': '2026-02-01' if edited and version == 2 else '2026-01-01',
                         'classification': 'restricted' if restricted else 'internal',
                         'audiences': ['security'] if restricted else ['staff', 'security'],
                         'sha256': digest(data), 'review_layout': name == 'table.pdf'})
    (root / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
