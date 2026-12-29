#!/usr/bin/env python3
"""提交前一致性检查：字段完整性、重名、截图/缩略图、shots_index 同步。
用法：python3 tools/validate.py   （有问题时退出码 1）"""
import json, os, subprocess, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)

errors, warnings = [], []

data = json.load(open('weapons.json', encoding='utf-8'))
cols = data.get('columns', [])
weapons = data.get('weapons', [])
files = set(os.listdir('shots'))

seen = {}
for i, w in enumerate(weapons):
    name = w.get('武器名') or f'#{i}'
    for c in cols:
        if c not in w:
            errors.append(f'缺字段「{c}」: {name}')
    for k in w:
        if k not in cols and k not in ('截图文件',):
            errors.append(f'多余字段「{k}」: {name}')
    if name in seen:
        errors.append(f'重名: {name}')
    seen[name] = i
    p = w.get('截图文件') or ''
    if not p:
        errors.append(f'缺截图文件: {name}')
    else:
        f = os.path.basename(p)
        if f not in files:
            errors.append(f'截图不存在: {p}')
        stem = os.path.splitext(f)[0]
        if stem + '_s.jpg' not in files:
            warnings.append(f'无缩略图(_s.jpg): {name}')

# shots_index.json 与 build_shots_index.py 结果一致？
before = open('shots_index.json', encoding='utf-8').read()
subprocess.run([sys.executable, 'tools/build_shots_index.py'], check=True,
               stdout=subprocess.DEVNULL)
after = open('shots_index.json', encoding='utf-8').read()
if before != after:
    open('shots_index.json', 'w', encoding='utf-8').write(before)  # 还原
    errors.append('shots_index.json 过期，请运行 python3 tools/build_shots_index.py')

print(f'武器 {len(weapons)} 把，系列 {len({w.get("系列") for w in weapons})} 个')
for w in warnings[:20]:
    print('WARN:', w)
if len(warnings) > 20:
    print(f'WARN: ... 另有 {len(warnings) - 20} 条')
for e in errors:
    print('ERROR:', e)
print('OK' if not errors else f'FAILED ({len(errors)} errors)')
sys.exit(1 if errors else 0)
