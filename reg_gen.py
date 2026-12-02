#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""注册泛化测试集 + 检查它是否真的“新”（与训练集问法的相似度）"""
import json
import re

PUNCT = re.compile(r'[\s，。！？；：、“”‘’（）《》〈〉·—…,.!?;:"\'()\[\]{}]')
D = '/mnt/workspace/data_set'
NEW = D + '/gen_test.json'


def g(s, n=2):
    t = PUNCT.sub('', s)
    return {t[i:i + n] for i in range(len(t) - n + 1)} if len(t) >= n else set()


def cont(a, b):
    ga, gb = g(a), g(b)
    return len(ga & gb) / max(1, min(len(ga), len(gb)))


tr = json.load(open(D + '/museum_fold1_train.json', encoding='utf-8'))
new = json.load(open(NEW, encoding='utf-8'))

# ---------- 1) 注册 ----------
info_p = '/mnt/workspace/LLaMA-Factory/data/dataset_info.json'
info = json.load(open(info_p, encoding='utf-8'))
info['museum_gen26'] = {
    "file_name": NEW,
    "formatting": "alpaca",
    "columns": {"prompt": "instruction", "query": "input",
                "response": "output", "history": "history"}
}
json.dump(info, open(info_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('已注册 key: museum_gen26（注册表共 %d 条）' % len(info))
print()

# ---------- 2) 相似度检查 ----------
print('泛化测试集 %d 条，与训练集 %d 条逐条比对（包含度）：' % (len(new), len(tr)))
rows = []
for x in new:
    best, bq = 0.0, ''
    for y in tr:
        c = cont(x['instruction'], y['instruction'])
        if c > best:
            best, bq = c, y['instruction']
    rows.append((best, x['instruction'], bq))

rows.sort(reverse=True)
print()
print('最相似的 10 条（包含度越高越“不算新”）：')
for c, q, bq in rows[:10]:
    print('  %.2f  %s' % (c, q))
    print('        ←→ %s' % bq)
print()
hi = [r for r in rows if r[0] >= 0.70]
mid = [r for r in rows if 0.55 <= r[0] < 0.70]
print('包含度 ≥0.70（不够新，需要改写）: %d 条' % len(hi))
for c, q, bq in hi:
    print('    %.2f  %s' % (c, q))
print('包含度 0.55~0.70（偏近，可接受）: %d 条' % len(mid))
for c, q, bq in mid:
    print('    %.2f  %s' % (c, q))
print('包含度 <0.55（足够新）: %d 条' % (len(rows) - len(hi) - len(mid)))
