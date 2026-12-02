#!/bin/bash
# ============================================================
#  k 折训练进度查看器（在 DSW 服务器上运行）
#
#    bash /mnt/workspace/folds/status.sh        # 看一次
#    bash /mnt/workspace/folds/status.sh -w     # 每 15 秒自动刷新（Ctrl+C 退出）
#
#  登录 DSW 后也可以直接敲快捷命令（已配好 .bashrc 别名）：
#    st      # 看一次
#    stw     # 自动刷新
# ============================================================

SELF="$(readlink -f "$0" 2>/dev/null || echo "$0")"

if [ "${1:-}" = "-w" ]; then
  while true; do
    printf '\033[2J\033[3J\033[H'
    bash "$SELF"
    echo
    echo "──── 每 15 秒自动刷新 · 按 Ctrl+C 退出 ────"
    sleep 15
  done
  exit 0
fi

cd /mnt/workspace/folds 2>/dev/null || { echo "训练尚未启动（/mnt/workspace/folds 不存在）"; exit 0; }

echo "═══════════════ 总进度 ═══════════════"
cat progress.txt
echo
d=$(ls fold*.done 2>/dev/null | wc -l)
if [ -f all.done ]; then
  echo "▶ 状态：全部 5 折已完成"
elif [ "$d" -gt 0 ]; then
  echo "▶ 状态：已完成 $d/5 折，正在跑第 $((d+1)) 折"
else
  echo "▶ 状态：第 1 折运行中"
fi

echo
echo "═══════════════ 各折完成情况 ═══════════════"
for i in 1 2 3 4 5; do
  if [ -f "fold$i.done" ]; then
    R="/mnt/workspace/LLaMA-Factory/saves/museum_f$i/all_results.json"
    extra=""
    [ -f "$R" ] && extra=" | $(grep -oE '"(train_loss|eval_loss)": [0-9.]+' "$R" | tr '\n' ' ')"
    echo "  fold$i : 完成（退出码 $(cat fold$i.done)）$extra"
  elif [ -f "fold$i.log" ]; then
    echo "  fold$i : 运行中"
  else
    echo "  fold$i : 未开始"
  fi
done

echo
echo "═══════════════ 当前折进度 ═══════════════"
cur=$(ls -t fold*.log 2>/dev/null | head -1)
if [ -n "$cur" ]; then
  N=$(echo "$cur" | grep -oE "[0-9]+")
  echo "日志：$cur     （完整看：cat /mnt/workspace/folds/$cur）"
  tail -c 1500 "$cur" | tr "\r" "\n" | grep -aE "[0-9]+/[0-9]+ \[" | tail -1 | sed "s/^ */  /"
  TL="/mnt/workspace/LLaMA-Factory/saves/museum_f$N/trainer_log.jsonl"
  if [ -f "$TL" ]; then
    echo "  ── loss / eval_loss（最近 8 条）──"
    grep -oE '"(loss|eval_loss)": [0-9.]+' "$TL" | tail -8 | sed "s/^/    /"
  else
    echo "  （loss 日志在首次保存点后生成，约 5 分钟）"
  fi
fi

echo
echo "═══════════════ 训练进程 ═══════════════"
pgrep -af "llamafactory-cli train" | sed 's/^/  /' | cut -c1-140
[ -z "$(pgrep -f 'llamafactory-cli train')" ] && echo "  （无训练进程在跑）"

echo
echo "═══════════════ GPU ═══════════════"
nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader | sed 's/^/  /'

# ---------- 评测阶段 ----------
if [ -d /mnt/workspace/predict ]; then
  echo
  echo "═══════════════ 评测阶段 ═══════════════"
  if [ -f /mnt/workspace/predict/ALL_EVAL_DONE ]; then
    echo "  评测已完成    查看报告：cat /mnt/workspace/predict/report.txt"
  elif [ -f /mnt/workspace/predict/EVAL_FAILED ]; then
    echo "  评测失败（预测产物缺失）"
    tail -3 /mnt/workspace/predict/queue.log | sed 's/^/  /'
    ls /mnt/workspace/predict/pred_*.done 2>/dev/null | sed 's/^/    /'
  else
    if [ -s /mnt/workspace/predict/queue.log ]; then
      tail -2 /mnt/workspace/predict/queue.log | sed 's/^/  /'
    fi
    if [ -s /mnt/workspace/predict/progress.txt ]; then
      echo "  预测流水（末尾 4 行）："
      tail -4 /mnt/workspace/predict/progress.txt | sed 's/^/    /'
    fi
  fi
fi

# ---------- v2 实验 ----------
if [ -f /mnt/workspace/predict/v2_progress.txt ]; then
  echo
  echo "═══════════════ v2 实验（r=64 / 8 epoch）═══════════════"
  sed 's/^/  /' /mnt/workspace/predict/v2_progress.txt
  if [ -f /mnt/workspace/predict/v2_all.done ]; then
    echo "  全部完成   出对比数字：python3 /mnt/workspace/eval_pred.py /mnt/workspace/data_set/eval200.json /mnt/workspace/predict/v2_eval200 \"v2\""
  else
    TL=/mnt/workspace/predict/v2_train.log
    if [ -f "$TL" ]; then
      tail -c 400 "$TL" | tr "\r" "\n" | grep -aE "[0-9]+/[0-9]+ \[" | tail -1 | sed 's/^ */  训练中: /'
      grep -aoE '"(loss|eval_loss)": [0-9.]+' "$TL" 2>/dev/null | tail -3 | sed 's/^/    /'
    fi
  fi
fi
