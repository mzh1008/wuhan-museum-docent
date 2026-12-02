#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""单折/多折快速评测（不等全集跑完，用于即时反馈）
用法: python quick_eval.py 1 2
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
    if not m:
        return None
    return m[-1].strip().strip('　 。,，;；')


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


folds = [int(x) for x in sys.argv[1:]] or [1]
for i in folds:
    val = json.load(open('/mnt/workspace/data_set/museum_fold%d_val.json' % i, encoding='utf-8'))
    pf = '/mnt/workspace/predict/pred_f%d/generated_predictions.jsonl' % i
    if not os.path.exists(pf):
        print('fold%d 预测尚未就绪' % i)
        continue
    preds = [json.loads(l).get('predict', '') for l in open(pf, encoding='utf-8') if l.strip()]
    n = min(len(val), len(preds))
    s = l = nc = 0
    hall = Counter()
    hallok = Counter()
    hallloose = Counter()
    for j in range(n):
        g = gc(val[j]['output'])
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
            hallloose[h] += 1
    print('=' * 66)
    print('fold%d   n=%d   严格 %.2f%%   宽松 %.2f%%   未输出【出处】 %.2f%%'
          % (i, n, 100 * s / n, 100 * l / n, 100 * nc / n))
    print('-' * 66)
    for h, c in hall.most_common():
        print('  %-12s %3d 条   严格 %5.1f%%   宽松 %5.1f%%'
              % (h, c, 100 * hallok[h] / c, 100 * hallloose[h] / c))
    print()
