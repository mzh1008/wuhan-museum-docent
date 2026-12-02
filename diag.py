#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断：对比 训练集内 与 留出集(OOF) 的出处准确率"""
import json
import re

CITE = re.compile(r'【出处】\s*([^\n\r]+)')


def gc(t):
    m = CITE.findall(t or '')
    return m[-1].strip().strip('　 。,，;；') if m else None


def load(p):
    return [json.loads(l).get('predict', '') for l in open(p, encoding='utf-8') if l.strip()]


def stat(tag, golds, preds):
    n = min(len(golds), len(preds))
    ok = sum(1 for j in range(n) if golds[j] == gc(preds[j]))
    nc = sum(1 for j in range(n) if gc(preds[j]) is None)
    print('  %-34s 严格 %3d/%d = %5.1f%%    未输出【出处】 %d' % (tag, ok, n, 100 * ok / n, nc))
    return ok, n


print('=' * 78)
print('诊断：模型在「学过的出处」vs「没学过的出处」上的表现')
print('=' * 78)

# A) 训练集内（这些出处的知识模型训练时见过）
tr = json.load(open('/mnt/workspace/data_set/museum_fold1_train.json', encoding='utf-8'))[:100]
tr_pred = load('/mnt/workspace/predict/train_test/generated_predictions.jsonl')
stat('A 训练集内 100 条', [gc(x['output']) for x in tr], tr_pred)

# B) 留出集 OOF（这些出处的知识模型从未见过）
va = json.load(open('/mnt/workspace/data_set/museum_fold1_val.json', encoding='utf-8'))[:100]
va_pred = load('/mnt/workspace/predict/pred_f1/generated_predictions.jsonl')[:100]
stat('B 留出集 100 条（模型没见过）', [gc(x['output']) for x in va], va_pred)

print()
print('=' * 78)
print('训练集内 —— 前 8 条逐条对照（看模型是否真的记住了）')
print('=' * 78)
for j in range(min(8, len(tr_pred))):
    g = gc(tr[j]['output'])
    p = gc(tr_pred[j])
    print('[%d] Q: %s' % (j + 1, tr[j]['instruction']))
    print('    真实出处 : %s' % g)
    print('    模型输出 : %s   %s' % (p, '✓' if p == g else '✗'))
    print('    回答正文 : %s' % tr_pred[j].split('\n')[0][:88])
    print()
