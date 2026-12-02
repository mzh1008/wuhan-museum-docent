#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
出处准确率评测：5 折 OOF（2169 条）+ 基座基线

用法： python /mnt/workspace/eval_cite.py
产物： /mnt/workspace/predict/report.json
"""
import json
import os
import re
from collections import Counter, defaultdict

D = '/mnt/workspace/data_set'
P = '/mnt/workspace/predict'
OUT_JSON = os.path.join(P, 'report.json')

CITE = re.compile(r'【出处】\s*([^\n\r]+)')
PUNCT = re.compile(r'[\s，。！？；：、“”‘’（）《》〈〉·—…,.!?;:"\'()\[\]{}]')


def get_cite(text):
    """抽最后一个【出处】标记后的字符串"""
    ms = CITE.findall(text or '')
    if not ms:
        return None
    s = ms[-1].strip().strip('　 。,，;；')
    return s or None


def norm(s):
    return PUNCT.sub('', s or '')


def bigrams(s):
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) >= 2 else set()


def loose_eq(pred, gold):
    """宽松口径：归一化后相等，或 pred 覆盖 gold 字符 bigram ≥ 0.85"""
    if not pred or not gold:
        return False
    a, b = norm(pred), norm(gold)
    if a == b:
        return True
    gb = bigrams(b)
    if not gb:
        return False
    return len(gb & bigrams(a)) / len(gb) >= 0.85


def load_pred(path):
    """读 LLaMA-Factory 的 generated_predictions.jsonl"""
    if not os.path.exists(path):
        return None
    out = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except Exception:
                continue
            out.append(o.get('predict') or o.get('predictions') or '')
    return out


def hall_of(cite):
    return cite.split(' · ')[0] if cite else '（无）'


def evaluate(records, preds, tag):
    """records: [{q, gold}]; preds: [str]"""
    n = min(len(records), len(preds))
    rows = []
    for i in range(n):
        gold = records[i]['gold']
        raw = preds[i]
        pred = get_cite(raw)
        rows.append({
            'fold': records[i].get('fold'),
            'hall': hall_of(gold),
            'q': records[i]['q'],
            'gold': gold,
            'pred': pred,
            'strict': pred == gold,
            'loose': loose_eq(pred, gold),
            'no_cite': pred is None,
        })
    total = len(rows)
    s = sum(r['strict'] for r in rows)
    l = sum(r['loose'] for r in rows)
    nc = sum(r['no_cite'] for r in rows)
    rep = {
        'tag': tag,
        'total': total,
        'strict': s, 'strict_pct': round(100 * s / total, 2) if total else 0,
        'loose': l, 'loose_pct': round(100 * l / total, 2) if total else 0,
        'no_cite': nc, 'no_cite_pct': round(100 * nc / total, 2) if total else 0,
        'by_hall': {},
        'rows': rows,
    }
    by = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        b = by[r['hall']]
        b[0] += 1
        b[1] += r['strict']
        b[2] += r['loose']
    for h, (t, ss, ll) in sorted(by.items()):
        rep['by_hall'][h] = {
            'n': t,
            'strict_pct': round(100 * ss / t, 2),
            'loose_pct': round(100 * ll / t, 2),
        }
    return rep


def print_report(rep):
    print('=' * 74)
    print('  %s' % rep['tag'])
    print('=' * 74)
    print('  样本数 %d' % rep['total'])
    print('  严格匹配（逐字相等）  : %5d / %d = %6.2f%%' % (rep['strict'], rep['total'], rep['strict_pct']))
    print('  宽松匹配（≥85%字符覆盖）: %5d / %d = %6.2f%%' % (rep['loose'], rep['total'], rep['loose_pct']))
    print('  未输出【出处】        : %5d / %d = %6.2f%%' % (rep['no_cite'], rep['total'], rep['no_cite_pct']))
    print()
    print('  ── 按馆拆分 ──')
    print('  %-12s %6s %10s %10s' % ('馆', '条数', '严格', '宽松'))
    for h, v in rep['by_hall'].items():
        print('  %-12s %6d %9.2f%% %9.2f%%' % (h, v['n'], v['strict_pct'], v['loose_pct']))
    print()


def main():
    # ---------- 1) 5 折 OOF ----------
    records = []
    fold_stats = []
    for i in range(1, 6):
        val_path = os.path.join(D, 'museum_fold%d_val.json' % i)
        pred_path = os.path.join(P, 'pred_f%d' % i, 'generated_predictions.jsonl')
        if not os.path.exists(val_path):
            print('[跳过] 缺 %s' % val_path)
            continue
        val = json.load(open(val_path, encoding='utf-8'))
        preds = load_pred(pred_path)
        if preds is None:
            print('[跳过] fold%d 无预测文件 %s' % (i, pred_path))
            continue
        if len(preds) != len(val):
            print('[警告] fold%d 行数不一致: val=%d pred=%d，按较小长度取' % (i, len(val), len(preds)))
        n = min(len(val), len(preds))
        for j in range(n):
            records.append({
                'fold': i,
                'q': val[j]['instruction'],
                'gold': get_cite(val[j]['output']),
            })
        fold_stats.append((i, n))
        print('[载入] fold%d: val %d 条，预测 %d 条' % (i, len(val), len(preds)))

    rep_oof = None
    if records:
        # 逐折分别评测，便于看折间差异
        per_fold = {}
        for i, n in fold_stats:
            sub = [r for r in records if r['fold'] == i]
            sub_preds = []
            preds = load_pred(os.path.join(P, 'pred_f%d' % i, 'generated_predictions.jsonl'))
            sub_preds = preds[:len(sub)]
            pf = evaluate(sub, sub_preds, 'fold%d（val %d 条）' % (i, len(sub)))
            per_fold['fold%d' % i] = {k: v for k, v in pf.items() if k != 'rows'}
            print()
            print_report(pf)

        # 汇总 OOF
        all_preds = []
        for i, n in fold_stats:
            preds = load_pred(os.path.join(P, 'pred_f%d' % i, 'generated_predictions.jsonl'))
            all_preds.extend(preds[:len([r for r in records if r['fold'] == i])])
        rep_oof = evaluate(records, all_preds, 'OOF 汇总（5 折拼合，覆盖全部 val）')
        print()
        print_report(rep_oof)
        rep_oof['per_fold'] = per_fold

    # ---------- 2) 基座基线 ----------
    rep_base = None
    alljson = os.path.join(D, 'dataset.all.cited.aug.json')
    base_pred = load_pred(os.path.join(P, 'pred_base', 'generated_predictions.jsonl'))
    if os.path.exists(alljson) and base_pred is not None:
        allrec = json.load(open(alljson, encoding='utf-8'))
        if len(base_pred) != len(allrec):
            print('[警告] 基线行数不一致: 数据=%d 预测=%d' % (len(allrec), len(base_pred)))
        n = min(len(allrec), len(base_pred))
        brecs = [{'fold': None, 'q': allrec[j]['instruction'], 'gold': get_cite(allrec[j]['output'])}
                 for j in range(n)]
        rep_base = evaluate(brecs, base_pred[:n], '基座模型基线（未微调，全量 %d 条）' % n)
        print()
        print_report(rep_base)
    else:
        print('[跳过] 基线预测尚未就绪')

    # ---------- 3) 落盘 ----------
    os.makedirs(P, exist_ok=True)
    save = {}
    if rep_oof:
        save['oof'] = {k: v for k, v in rep_oof.items() if k != 'rows'}
        # 失败样例
        fails = [r for r in rep_oof['rows'] if not r['strict']]
        save['failed_examples'] = fails[:60]
    if rep_base:
        save['baseline'] = {k: v for k, v in rep_base.items() if k != 'rows'}
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(save, f, ensure_ascii=False, indent=1)
    print('结果已写入 %s' % OUT_JSON)

    # ---------- 4) 结论 ----------
    print()
    print('=' * 74)
    if rep_oof:
        ok = rep_oof['strict_pct'] >= 95
        print('  验收线 95%%（严格口径）：%s  （实测 %.2f%%）' % ('达标' if ok else '未达标', rep_oof['strict_pct']))
        if rep_base:
            print('  对照：基座基线 %.2f%% → 微调后 %.2f%%，提升 %.2f 个百分点' % (
                rep_base['strict_pct'], rep_oof['strict_pct'],
                rep_oof['strict_pct'] - rep_base['strict_pct']))
    print('=' * 74)


if __name__ == '__main__':
    main()
