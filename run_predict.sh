#!/bin/bash
# ============================================================
#  5 折 adapter 各自预测自己的 val（拼 OOF）+ 基座基线预测全量
#  运行：bash /mnt/workspace/run_predict.sh
#  产物：/mnt/workspace/predict/pred_f{1..5}/generated_predictions.jsonl
#        /mnt/workspace/predict/pred_base/generated_predictions.jsonl
# ============================================================
set -u
LF=/mnt/workspace/LLaMA-Factory
BASE=/mnt/workspace/models/Qwen3-4B-Instruct-2507
OUT=/mnt/workspace/predict
cd "$LF" || exit 1
mkdir -p "$OUT"
: > "$OUT/progress.txt"
echo "START $(date '+%F %T')" >> "$OUT/progress.txt"

COMMON="--stage sft --do_predict --template qwen3_nothink --finetuning_type lora \
--predict_with_generate --cutoff_len 1024 --max_new_tokens 512 \
--per_device_eval_batch_size 8 --bf16 --flash_attn fa2 \
--overwrite_cache --overwrite_output_dir"

# ---------- 1) 5 折：每个 adapter 预测自己那折的 val ----------
for i in 1 2 3 4 5; do
  echo "[$(date '+%T')] predict fold$i START" >> "$OUT/progress.txt"
  CUDA_VISIBLE_DEVICES=0 llamafactory-cli train $COMMON \
    --model_name_or_path "$BASE" \
    --adapter_name_or_path "$LF/saves/museum_f$i" \
    --dataset "museum_f${i}_va" \
    --output_dir "$OUT/pred_f$i" > "$OUT/pred_f$i.log" 2>&1
  rc=$?
  echo "[$(date '+%T')] predict fold$i EXIT=$rc" >> "$OUT/progress.txt"
  echo "$rc" > "$OUT/pred_f$i.done"
done

# ---------- 2) 基座基线：未微调模型预测全量 ----------
echo "[$(date '+%T')] predict BASELINE START" >> "$OUT/progress.txt"
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train $COMMON \
  --model_name_or_path "$BASE" \
  --dataset museum_all \
  --output_dir "$OUT/pred_base" > "$OUT/pred_base.log" 2>&1
rc=$?
echo "[$(date '+%T')] predict BASELINE EXIT=$rc" >> "$OUT/progress.txt"
echo "$rc" > "$OUT/pred_base.done"

echo "ALL_DONE $(date '+%F %T')" >> "$OUT/progress.txt"
touch "$OUT/all.done"
