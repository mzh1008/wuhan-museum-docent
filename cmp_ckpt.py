#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""对比同一折不同 checkpoint 的出处准确率"""
import json
import re

CITE = re.compile(r'【出处】\s*([^\n\r]+)')


def gc(t):
    m = CITE.findall(t or '')
    return m[-1].strip().strip('　 。,，;；') if m else None


def load(p):
    return [json.loads(l).get('predict', '') for l in open(p, encoding='utf-8') if l.strip()]


val = json.load(open('/mnt/workspace/data_set/museum_fold1_val.json', encoding='utf-8'))[:60]
p50 = load('/mnt/workspace/predict/pred_f1/generated_predictions.jsonl')[:60]
p327 = load('/mnt/workspace/predict/ckpt327_test/generated_predictions.jsonl')

print('=' * 70)
print('同一折（fold1）不同 checkpoint 对比，前 60 条')
print('=' * 70)
for tag, preds in (('step50 (best)', p50), ('step327', p327)):
    n = min(len(val), len(preds))
    m = val[:n]
    ok = sum(1 for j in range(n) if gc(m[j]['output']) == gc(preds[j]))
    nc = sum(1 for j in range(n) if gc(preds[j]) is None)
    print('  %-14s 严格 %2d/%d = %5.1f%%    未输出【出处】 %d' % (tag, ok, n, 100 * ok / n, nc))

print()
print('=' * 70)
print('step327 前 6 条逐条对照')
print('=' * 70)
for j in range(min(6, len(p327))):
    print('Q: %s' % val[j]['instruction'])
    print('   真实出处 : %s' % gc(val[j]['output']))
    print('   step327  : %s' % gc(p327[j]))
    print('   回答正文 : %s' % p327[j].split('\n')[0][:90])
    print()
