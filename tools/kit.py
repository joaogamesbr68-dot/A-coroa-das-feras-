#!/usr/bin/env python3
"""ACF bootstrap: contract validation, task ownership, challenge graph, routing."""
import argparse, json, re, sys, hashlib
from pathlib import Path
try:
    import jsonschema, yaml
except ImportError:
    print('Install requirements.txt in a local virtual environment', file=sys.stderr); sys.exit(2)
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def schema(name): return read(ROOT/'schemas'/f'{name}.schema.json')
def validate_one(p,n):
    data=read(p); validator=jsonschema.Draft202012Validator(schema(n))
    if n=='reference_spec' and isinstance(data,list):
        for item in data: validator.validate(item)
    else: validator.validate(data)
def frontmatter(p):
    s=p.read_text(encoding='utf-8'); parts=s.split('---',2)
    if len(parts)!=3 or parts[0].strip(): raise ValueError(f'{p}: missing frontmatter')
    d=yaml.safe_load(parts[1]); assert isinstance(d,dict) and d.get('name') and d.get('description'),p
    return d

def infer(p):
    if p.name.endswith('.lvl.json'): return 'level'
    if 'challenges' in p.parts:return 'challenge_spec'
    if 'tasks' in p.parts:return 'task_contract'
    if 'enemies' in p.parts and p.parent.name=='enemies':return 'enemy_spec'
    if 'specs' in p.parts and p.name.endswith('.spec.json'):return 'sprite_spec'
    if (ROOT/'schemas'/f'{p.stem}.schema.json').exists(): return p.stem
    return None

def validate(path=None):
    count=0
    paths=[Path(path)] if path else [ROOT/'docs',ROOT/'data',ROOT/'examples',ROOT/'levels']
    for base in paths:
        if not base.is_absolute():base=ROOT/base
        if not base.exists():raise ValueError(f'Path missing: {base}')
        for p in sorted(base.rglob('*.json')) if base.is_dir() else [base]:
            n=infer(p)
            if n:validate_one(p,n);count+=1
    if path is None:
        for p in (ROOT/'schemas').glob('*.json'):jsonschema.Draft202012Validator.check_schema(read(p))
        ss={}
        for p in (ROOT/'.claude/skills').glob('*/SKILL.md'):
            d=frontmatter(p);assert d['name']==p.parent.name,p;ss[d['name']]=d
        assert len(ss)==40,len(ss)
        agents=list((ROOT/'.claude/agents').glob('*.md'));assert len(agents)==15,len(agents)
        for p in agents:
            d=frontmatter(p);assert d['name']==p.stem,p
            for s in d.get('skills',[]):assert s in ss,(p,s)
        for m in read(ROOT/'references/CA/manifest.json'):
            p=ROOT/m['file'];assert p.exists(),p
            assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'],p
        for ref in read(ROOT/'docs/project_brief.json')['references']:
            if 'file' in ref:assert (ROOT/ref['file']).is_file(),ref
        for r in ['README_DO_PACOTE.md','PROMPT_INICIAL.md','CLAUDE.md','docs/HANDOFF.md','docs/production_plan.md','tools/TOOLS_SPEC.md']:assert (ROOT/r).is_file(),r
        print(f'PASS: {len(agents)} agents, {len(ss)} skills, 6 concept hashes, schemas and required files')
    print(f'PASS: {count} JSON contracts validated')

def challenges():
    items=[read(p) for p in sorted((ROOT/'data/challenges').glob('*.json'))]; ids={x['id'] for x in items}
    assert len(ids)==len(items),'Duplicate challenge IDs'
    b=read(ROOT/'docs/project_brief.json'); allowed=set(b['verbs']+b['unique_mechanics']); graph={x['id']:x['prerequisites'] for x in items}
    for x in items:
        assert set(x['mechanics'])<=allowed,(x['id'],x['mechanics'])
        assert set(x['prerequisites'])<=ids,x['id']
    visited=set(); active=set()
    def dfs(i):
        if i in active:raise ValueError(f'Cycle: {i}')
        if i in visited:return
        active.add(i)
        for k in graph[i]:dfs(k)
        active.remove(i);visited.add(i)
    for i in graph:dfs(i)
    print(f'PASS: {len(items)} challenges, no missing prerequisites or cycles')

def tasks():
    items=[]
    for p in sorted((ROOT/'data/tasks').glob('*.json')):
        validate_one(p,'task_contract');x=read(p)
        if x['status']=='in_progress':items.append(x)
    if len(items)>3:raise ValueError('More than 3 active tasks')
    seen=[]
    for t in items:
        for s in t['constraints']['editable_paths']:
            # Require literal relative paths/directories, not glob patterns. Conservative prefix collision.
            if Path(s).is_absolute() or '..' in Path(s).parts or any(c in s for c in '*?['):raise ValueError(f'Nonliteral/unsafe path: {s}')
            p=Path(s)
            for q,i in seen:
                if i!=t['task_id'] and (p==q or p in q.parents or q in p.parents):raise ValueError(f'Ownership collision: {p} / {q}')
            seen.append((p,t['task_id']))
    print(f'PASS: {len(items)} active tasks, no path collisions')

def route(q):
    q=q.lower();tokens=set(re.findall(r'\w+',q));scores=[]
    for p in (ROOT/'.claude/skills').glob('*/SKILL.md'):
        d=frontmatter(p); words=set(re.findall(r'\w+',d['description'].lower()+' '+d['name'].replace('-',' ')))
        scores.append((len(tokens&words),d['name']))
    print('Heuristic only: '+', '.join(n for v,n in sorted(scores,reverse=True)[:3] if v>0))

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    v=sub.add_parser('validate');v.add_argument('path',nargs='?')
    for n,c in [('challenges','lint'),('task','check'),('gates','show')]:
        a=sub.add_parser(n);a.add_argument('action',choices=[c])
    r=sub.add_parser('route');r.add_argument('query')
    a=p.parse_args()
    try:
        if a.cmd=='validate':validate(a.path)
        elif a.cmd=='challenges':challenges()
        elif a.cmd=='task':tasks()
        elif a.cmd=='gates':print(json.dumps(read(ROOT/'data/gate_status.json'),ensure_ascii=False,indent=2))
        elif a.cmd=='route':route(a.query)
        return 0
    except Exception as e:print(f'FAIL: {e}',file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
