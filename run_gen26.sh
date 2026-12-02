#!/bin/bash
# ============================================================
#  等 v2 全部跑完后，用 gen26（新问法泛化测试集）测 v1 与 v2
#  v1 = saves/museum_f1/checkpoint-327      (r16 / 3ep)
#  v2 = saves/museum_v2_f1                  (r64 / 8ep)
# ============================================================
set -u
LF=/mnt/workspace/LLaMA-Factory
P=/mnt/workspace/predict
BASE=/mnt/workspace/models/Qwen3-4B-Instruct-2507
cd "$LF" || exit 1

log() { echo "[$(date '+%T')] $*" >> "$P/gen26_progress.txt"; }
: > "$P/gen26_progress.txt"
log "排队中，等待 v2 跑完 (v2_all.done)"
while [ ! -f "$P/v2_all.done" ]; do
  sleep 20
done

PRED="--stage sft --do_predict --template qwen3_nothink --finetuning_type lora \
--predict_with_generate --cutoff_len 1024 --max_new_tokens 512 \
--per_device_eval_batch_size 8 --bf16 --flash_attn fa2 \
--overwrite_cache --overwrite_output_dir"

log "v1 在 gen26 上预测 START"
rm -rf "$P/v1_gen26"
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train $PRED \
  --model_name_or_path "$BASE" \
  --adapter_name_or_path "$LF/saves/museum_f1/checkpoint-327" \
  --eval_dataset museum_gen26 \
  --output_dir "$P/v1_gen26" > "$P/v1_gen26.log" 2>&1
log "v1 gen26 EXIT=$?"

log "v2 在 gen26 上预测 START"
rm -rf "$P/v2_gen26"
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train $PRED \
  --model_name_or_path "$BASE" \
  --adapter_name_or_path "$LF/saves/museum_v2_f1" \
  --eval_dataset museum_gen26 \
  --output_dir "$P/v2_gen26" > "$P/v2_gen26.log" 2>&1
log "v2 gen26 EXIT=$?"

log "ALL_DONE"
touch "$P/gen26_all.done"
