#!/bin/bash
# ============================================================
#  自动跟随「当前正在跑的折」的日志
#  折切换时自动切到新文件，5 折全部结束后自动退出
#
#     sf          （快捷命令，已配好别名）
#     bash /mnt/workspace/folds/follow.sh
#
#  Ctrl+C 退出
# ============================================================
cd /mnt/workspace/folds 2>/dev/null || { echo "找不到 /mnt/workspace/folds"; exit 1; }

cur_prev=""
tpid=""
cleanup() { [ -n "$tpid" ] && kill "$tpid" 2>/dev/null; echo ""; echo "已退出跟随。"; exit 0; }
trap cleanup INT TERM

echo "正在跟随当前折的日志（Ctrl+C 退出）..."

while true; do
  if [ -f all.done ]; then
    [ -n "$tpid" ] && kill "$tpid" 2>/dev/null
    echo ""
    echo "════════ 5 折全部完成 ════════"
    tail -12 progress.txt
    exit 0
  fi

  cur=$(ls -t fold*.log 2>/dev/null | head -1)
  if [ -n "$cur" ] && [ "$cur" != "$cur_prev" ]; then
    [ -n "$tpid" ] && kill "$tpid" 2>/dev/null
    echo ""
    echo "════════ 开始跟随 $cur ════════"
    tail -n 8 -f "$cur" &
    tpid=$!
    cur_prev="$cur"
  fi
  sleep 5
done
