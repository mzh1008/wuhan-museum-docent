#!/bin/bash
# ============================================================
#  DSW 五折训练 · 进度查看器
#
#  用法（在 **Git Bash** 里，于本目录执行）：
#     bash dsw.sh            # 总进度 + 各折状态 + loss + GPU
#     bash dsw.sh status     # 同上
#     bash dsw.sh log        # 当前折完整日志
#     bash dsw.sh log 3      # 看第 3 折日志
#     bash dsw.sh loss       # 只看 loss 曲线
#     bash dsw.sh gpu        # GPU 占用
#     bash dsw.sh files      # 产物大小
#     bash dsw.sh stop       # 中断训练（慎用）
#
#  不在 Git Bash 里？可以用任意终端跑这一行（PowerShell / CMD 均可）：
#     ssh dsw "bash /mnt/workspace/folds/status.sh"
#
#  连接参数全部在 C:/Users/92151/.ssh/config 的 `dsw` 条目里
#  （含 proxyclient 隧道、密钥、known_hosts），这里不再重复写。
# ============================================================

run() {
  ssh -o ConnectTimeout=30 -o BatchMode=yes dsw "$@" 2>&1 | grep -v "Permanently added"
}

CMD="${1:-status}"

case "$CMD" in

status)
  # 逻辑放在远端 /mnt/workspace/folds/status.sh，本地与远端共用一份，避免不同步
  run "bash /mnt/workspace/folds/status.sh"
  ;;

log)
  N="${2:-}"
  run "cd /mnt/workspace/folds
    if [ -z \"$N\" ]; then N=\$(ls -t fold*.log 2>/dev/null | head -1 | grep -oE '[0-9]+'); fi
    f=fold\${N}.log
    [ -f \"\$f\" ] || { echo \"没有 \$f\"; exit 0; }
    echo \"═══════ \$f 完整日志（\$(wc -l < \$f) 行）═══════\"
    cat \"\$f\""
  ;;

loss)
  run 'for i in 1 2 3 4 5; do
      TL="/mnt/workspace/LLaMA-Factory/saves/museum_f$i/trainer_log.jsonl"
      [ -f "$TL" ] || continue
      echo "════════════ fold$i ════════════"
      grep -oE "\"(current_steps|loss|eval_loss|epoch)\": [0-9.]+" "$TL" | tail -26
      if [ -f "/mnt/workspace/folds/fold$i.done" ]; then
        echo "  → 已完成，退出码 $(cat /mnt/workspace/folds/fold$i.done)"
      fi
    done
    echo
    echo "════════════ 已完成折的汇总 ════════════"
    for i in 1 2 3 4 5; do
      R="/mnt/workspace/LLaMA-Factory/saves/museum_f$i/all_results.json"
      [ -f "$R" ] && { echo "--- fold$i ---"; cat "$R"; echo; }
    done
    echo "（若上面为空说明还没有折跑完）"
  '
  ;;

gpu)
  run 'nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader
    echo
    nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader'
  ;;

files)
  run 'cd /mnt/workspace/LLaMA-Factory && echo "=== 各折产物 ==="; du -sh saves/museum_f* 2>/dev/null; echo; echo "=== 日志 ==="; ls -la /mnt/workspace/folds/'
  ;;

stop)
  echo "正在中断训练..."
  run 'pkill -f "llamafactory-cli train"; pkill -f run_folds.sh; sleep 2; echo "已中断"; pgrep -af "llamafactory-cli train" || echo "无残留进程"'
  ;;

*)
  echo "用法: bash dsw.sh [status|log [N]|loss|gpu|files|stop]"
  ;;
esac
