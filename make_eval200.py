#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""从 fold1 训练集随机抽 200 条做固定评估集（跨出处、可复现），并注册到 LLaMA-Factory"""
import json
import random
import os
from collections import Counter

random.seed(42)
D = '/mnt/workspace/data_set'
tr = json.load(open(os.path.join(D, 'museum_fold1_train.json'), encoding='utf-8'))

idx = sorted(random.sample(range(len(tr)), 200))
sub = [tr[i] for i in idx]
json.dump(sub, open(os.path.join(D, 'eval200.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)

c = Counter(x['output'].split('【出处】')[1].strip() for x in sub)
print('评估集 eval200.json 已生成：%d 条，覆盖 %d 个出处' % (len(sub), len(c)))
for k, v in sorted(c.items(), key=lambda t: -t[1]):
    print('   %2d 条  %s' % (v, k))

# ---------- 注册到 dataset_info.json ----------
info_p = '/mnt/workspace/LLaMA-Factory/data/dataset_info.json'
info = json.load(open(info_p, encoding='utf-8'))
info['museum_eval200'] = {
    "file_name": "/mnt/workspace/data_set/eval200.json",
    "formatting": "alpaca",
    "columns": {"prompt": "instruction", "query": "input",
                "response": "output", "history": "history"}
}
json.dump(info, open(info_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print()
print('已注册 key: museum_eval200 （注册表条目数 %d）' % len(info))
