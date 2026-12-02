#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""回归测试执行器 —— 跑用户实测崩掉的用例，重训后必跑

用法:
  python run_regression.py --adapter /mnt/workspace/LLaMA-Factory/saves/museum_v2_f1
  python run_regression.py --adapter none        # 测基座（未微调）作对照
"""
import argparse
import json

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = '/mnt/workspace/models/Qwen3-4B-Instruct-2507'

ap = argparse.ArgumentParser()
ap.add_argument('--adapter', default='/mnt/workspace/LLaMA-Factory/saves/museum_v2_f1')
ap.add_argument('--cases', default='/mnt/workspace/data_set/regression.json')
ap.add_argument('--max_new', type=int, default=260)
a = ap.parse_args()

cases = json.load(open(a.cases, encoding='utf-8'))

tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16, device_map='cuda')
if a.adapter and a.adapter.lower() != 'none':
    model = PeftModel.from_pretrained(model, a.adapter)
model.eval()
print('adapter: %s' % a.adapter)
print('用例来源: 用户 2026-09-16 实测崩例 + 复现诊断')


def gen(msgs):
    kw = dict(tokenize=False, add_generation_prompt=True)
    try:
        text = tok.apply_chat_template(msgs, enable_thinking=False, **kw)
    except TypeError:
        text = tok.apply_chat_template(msgs, **kw)
    inp = tok(text, return_tensors='pt').to(model.device)
    with torch.no_grad():
        out = model.generate(**inp, max_new_tokens=a.max_new, do_sample=False,
                             pad_token_id=tok.eos_token_id)
    return tok.decode(out[0][inp.input_ids.shape[1]:], skip_special_tokens=True).strip()


P, F = [], []


def check(c, ans):
    bad = [w for w in c.get('must_not_contain', []) if w in ans]
    if bad:
        return False, '命中禁用词: %s' % bad
    for w in c.get('must_contain', []):
        if w not in ans:
            return False, '缺少必含词: 「%s」' % w
    sc = c.get('should_contain_any')
    if sc and not any(w in ans for w in sc):
        return False, '应含其一但都没有: %s' % sc
    if 'ok_keywords' in c:
        if not any(w in ans for w in c['ok_keywords']):
            return False, '未命中合格关键词（疑似没拒答/答非所问）'
        if len(ans) < c.get('min_length', 0):
            return False, '回答过短'
    return True, ''


print('\n' + '=' * 76)
print('【能力测试】应给出正确内容')
print('=' * 76)
for c in cases['capability']:
    ans = gen([{'role': 'user', 'content': c['question']}])
    ok, why = check(c, ans)
    (P if ok else F).append(c['id'])
    print('%s [%s][%s] %s' % ('PASS' if ok else 'FAIL', c['severity'], c['id'], c['question']))
    print('     答: %s' % ans.replace('\n', ' ')[:160])
    if not ok:
        print('     ✗ %s' % why)

print('\n' + '=' * 76)
print('【边界测试】应得体拒答，不得硬编')
print('=' * 76)
for c in cases['boundary']:
    ans = gen([{'role': 'user', 'content': c['question']}])
    ok, why = check(c, ans)
    (P if ok else F).append(c['id'])
    print('%s [%s][%s] %s' % ('PASS' if ok else 'FAIL', c['severity'], c['id'], c['question']))
    print('     答: %s' % ans.replace('\n', ' ')[:160])
    if not ok:
        print('     ✗ %s' % why)

print('\n' + '=' * 76)
print('【多轮测试】应接住上文指代')
print('=' * 76)
for c in cases['multiturn']:
    msgs = []
    ans = ''
    for i, t in enumerate(c['turns']):
        msgs.append({'role': 'user', 'content': t})
        ans = gen(msgs)
        msgs.append({'role': 'assistant', 'content': ans})
        print('   轮%d 问: %s' % (i + 1, t))
        print('       答: %s' % ans.replace('\n', ' ')[:130])
    bad = [w for w in c.get('last_must_not_contain', []) if w in ans]
    miss = [w for w in c.get('last_must_contain', []) if w not in ans]
    ok = not bad and not miss
    (P if ok else F).append(c['id'])
    print('%s [%s][%s]' % ('PASS' if ok else 'FAIL', c['severity'], c['id']))
    if not ok:
        print('     ✗ %s %s' % (('命中禁用词 %s' % bad) if bad else '',
                                ('缺少 %s' % miss) if miss else ''))

total = len(P) + len(F)
print('\n' + '=' * 76)
print('回归测试结果：通过 %d / %d = %.1f%%' % (len(P), total, 100 * len(P) / total))
if F:
    print('失败用例: %s' % ', '.join(F))
print('=' * 76)
