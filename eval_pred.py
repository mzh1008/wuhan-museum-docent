#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""评估某次预测结果 vs gold
用法: python eval_pred.py <gold.json> <pred_dir> [标签]
"""
import json
import os
import re
import sys
from collections import Counter

CITE = re.compile(r'【出处】\s*([^\n\r]+)')
PUNCT = re.compile(r'[\s，。！？；：、“”‘’（）《》〈〉·—…,.!?;:"\'()\[\]{}]')


def gc(t):
    m = CITE.findall(t or '')
    return m[-1].strip().strip('　 。,，;；') if m else None


def norm(s):
    return PUNCT.sub('', s or '')


def bg(s):
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def loose(p, g):
    if not p or not g:
        return False
    a, b = norm(p), norm(g)
    if a == b:
        return True
    G = bg(b)
    return len(G & bg(a)) / len(G) >= 0.85 if G else False


def load(p):
    return [json.loads(l).get('predict', '') for l in open(p, encoding='utf-8') if l.strip()]


gold_file = sys.argv[1]
pred_dir = sys.argv[2]
tag = sys.argv[3] if len(sys.argv) > 3 else pred_dir

gold = json.load(open(gold_file, encoding='utf-8'))
pf = os.path.join(pred_dir, 'generated_predictions.jsonl')
if not os.path.exists(pf):
    print('找不到 %s' % pf)
    sys.exit(1)
preds = load(pf)
if len(preds) != len(gold):
    print('[警告] 行数不一致 gold=%d pred=%d，按较小值取' % (len(gold), len(preds)))

n = min(len(gold), len(preds))
s = l = nc = 0
hall = Counter()
hallok = Counter()
for j in range(n):
    g = gc(gold[j]['output'])
    p = gc(preds[j])
    h = (g or '').split(' · ')[0]
    hall[h] += 1
    if p is None:
        nc += 1
    if p == g:
        s += 1
        hallok[h] += 1
    if loose(p, g):
        l += 1

print('=' * 64)
print('【%s】n=%d   严格 %.1f%%   宽松 %.1f%%   未输出【出处】 %.1f%%'
      % (tag, n, 100 * s / n, 100 * l / n, 100 * nc / n))
print('-' * 64)
for h, c in hall.most_common():
    print('   %-14s %3d 条   严格 %5.1f%%' % (h, c, 100 * hallok[h] / c))
