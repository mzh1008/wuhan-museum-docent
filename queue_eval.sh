#!/bin/bash
# ============================================================
#  排队：等 5 折训练全部完成后，自动跑预测 + 评测
#  运行：setsid bash /mnt/workspace/queue_eval.sh > /dev/null 2>&1 &
#  产物：/mnt/workspace/predict/report.txt   ← 最终报告
#        /mnt/workspace/predict/ALL_EVAL_DONE ← 完成标志
# ============================================================
set -u
P=/mnt/workspace/predict
mkdir -p "$P"
: > "$P/queue.log"

echo "[$(date '+%F %T')] 排队中，等待 /mnt/workspace/folds/all.done ..." >> "$P/queue.log"
while [ ! -f /mnt/workspace/folds/all.done ]; do
  sleep 30
done

echo "[$(date '+%F %T')] 训练全部完成，开始逐折预测" >> "$P/queue.log"
bash /mnt/workspace/run_predict.sh

echo "[$(date '+%F %T')] 预测结束，开始评测" >> "$P/queue.log"
cd /mnt/workspace && python eval_cite.py > "$P/report.txt" 2>&1
echo "[$(date '+%F %T')] 评测完成，报告见 $P/report.txt" >> "$P/queue.log"

touch "$P/ALL_EVAL_DONE"
