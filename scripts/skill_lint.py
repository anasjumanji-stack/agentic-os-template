"""Lint SKILL.md files. Usage: python3 -I skill_lint.py <root> [<root> ...]
Prints one line per issue: <skill-dir> | <code> | <detail>. Exit 0 always.
"""
import os, re, sys, json

TRIGGER = re.compile(r'\b(use when|use whenever|use for|use this|use to|use it|use at|use before|use if|triggers?|read this|stop and check|whenever|when)\b', re.I)
SECRET = re.compile(r'(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-[A-Za-z0-9-]{10,})')
REF = re.compile(r'\]\(((?!https?:|mailto:|#)[^)\s]+\.(?:md|py|js|mjs|json|sh|html|txt))\)|`((?:references|scripts|examples|templates|assets)/[^`\s]+)`')

def parse_frontmatter(text):
    if not text.startswith('---'):
        return None, text
    end = text.find('\n---', 3)
    if end < 0:
        return None, text
    fm = text[3:end]
    body = text[end + 4:]
    data = {}
    key = None
    for line in fm.splitlines():
        m = re.match(r'^([A-Za-z_-]+):\s*(.*)$', line)
        if m:
            key = m.group(1)
            data[key] = m.group(2).strip()
        elif key and line.startswith((' ', '\t')):
            data[key] = (data[key] + ' ' + line.strip()).strip()
    for k, v in data.items():
        if v[:1] in '"\'' and v[-1:] == v[:1]:
            data[k] = v[1:-1]
        if v in ('|', '>', '>-', '|-'):
            data[k] = ''
    # block scalars: re-read
    for k in list(data):
        m = re.search(rf'^{k}:\s*[>|]-?\s*\n((?:[ \t]+.*\n?)+)', fm, re.M)
        if m:
            data[k] = ' '.join(l.strip() for l in m.group(1).splitlines())
    return data, body

def lint(skill_dir):
    issues = []
    p = os.path.join(skill_dir, 'SKILL.md')
    text = open(p, encoding='utf-8').read()
    fm, body = parse_frontmatter(text)
    d = os.path.basename(skill_dir.rstrip('/'))
    if fm is None:
        return [('no-frontmatter', 'SKILL.md has no --- frontmatter')]
    name = fm.get('name', '')
    desc = fm.get('description', '')
    if not name:
        issues.append(('no-name', ''))
    elif name != d:
        issues.append(('name-mismatch', f'name={name} dir={d}'))
    if name and not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name):
        issues.append(('name-format', name))
    if not desc:
        issues.append(('no-description', ''))
    else:
        if len(desc) > 1024:
            issues.append(('desc-too-long', f'{len(desc)} chars'))
        if len(desc) < 60:
            issues.append(('desc-too-short', f'{len(desc)} chars'))
        if not TRIGGER.search(desc):
            issues.append(('desc-no-trigger', 'description does not say when to use it'))
        if '<' in desc or '>' in desc:
            issues.append(('desc-angle-brackets', ''))
    lines = body.count('\n')
    if lines > 500:
        issues.append(('body-long', f'{lines} lines; move detail to references/'))
    if len(body.strip()) < 200:
        issues.append(('body-thin', f'{len(body.strip())} chars'))
    for m in REF.finditer(body):
        ref = m.group(1) or m.group(2)
        ref = ref.split('#')[0].rstrip('.,;:')
        if '<' in ref or '*' in ref or '{' in ref:
            continue
        if not os.path.exists(os.path.join(skill_dir, ref)):
            issues.append(('broken-ref', ref))
    if SECRET.search(text):
        issues.append(('secret-like', 'string looks like an API key'))
    return issues

def main(roots):
    total = 0
    skills = 0
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [x for x in dirnames if x not in ('.git', 'node_modules', '__pycache__')]
            if 'SKILL.md' in filenames:
                skills += 1
                for code, detail in lint(dirpath):
                    total += 1
                    print(f'{os.path.relpath(dirpath, root)} | {code} | {detail}')
    print(f'# skills={skills} issues={total}')

if __name__ == '__main__':
    main(sys.argv[1:])
