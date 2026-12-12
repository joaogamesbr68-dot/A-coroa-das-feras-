#!/usr/bin/env python3
"""Atualiza data/gate_status.json validando contra o schema.
Uso: gate.py set G0 NEEDS_HUMAN_REVIEW --evidence a.log b.png --notes "..." [--approved-by NOME]
Exit 0 ok, 1 validação, 2 uso."""
import argparse, json, sys, datetime
from pathlib import Path
import jsonschema
ROOT = Path(__file__).resolve().parents[1]
STATUSES = ['PASS', 'FAIL', 'BLOCKED', 'NOT_RUN', 'NEEDS_HUMAN_REVIEW']

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('set'); s.add_argument('gate', choices=[f'G{i}' for i in range(8)])
    s.add_argument('status', choices=STATUSES); s.add_argument('--evidence', nargs='*', default=[])
    s.add_argument('--notes', required=True); s.add_argument('--approved-by', default=None)
    a = ap.parse_args()
    p = ROOT/'data/gate_status.json'; data = json.loads(p.read_text(encoding='utf-8'))
    missing = [e for e in a.evidence if not (ROOT/e).exists()]
    if missing:
        print(f'FAIL: evidência inexistente: {missing}', file=sys.stderr); return 1
    if a.status == 'PASS' and not a.evidence:
        print('FAIL: PASS exige evidência', file=sys.stderr); return 1
    data['gates'][a.gate] = {'status': a.status, 'evidence': a.evidence, 'approved_by': a.approved_by,
                             'date': datetime.date.today().isoformat(), 'notes': a.notes}
    schema = json.loads((ROOT/'schemas/gate_status.schema.json').read_text(encoding='utf-8'))
    jsonschema.Draft202012Validator(schema).validate(data)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{a.gate} -> {a.status}'); return 0

if __name__ == '__main__':
    sys.exit(main())
