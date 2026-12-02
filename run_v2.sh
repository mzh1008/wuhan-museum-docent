#!/bin/bash
# ============================================================
#  v2 实验：验证「加大容量 + 增加训练量」能否修复欠拟合
#
#  对照设计：
#    基线 v1 = r16 / alpha32 / 3 epoch  (saves/museum_f1/checkpoint-327)
#    实验 v2 = r64 / alpha128 / 8 epoch
#    两者都在同一份固定评估集 museum_eval200（200 条，跨出处）上做生成级评测
#
#  改动点（只改这三处，便于归因）：
#    lora_rank   16 -> 64     (alpha 32 -> 128)
#    epochs       3 -> 8
#    batch      4x4 -> 2x8（有效 batch 不变，降显存峰值）
#    另加 gradient_checkpointing，防 r=64 时 OOM
#  刻意不加 load_best_model_at_end，让最终 adapter 就是训练最充分的那个
# ============================================================
set -u
LF=/mnt/workspace/LLaMA-Factory
P=/mnt/workspace/predict
BASE=/mnt/workspace/models/Qwen3-4B-Instruct-2507
cd "$LF" || exit 1
mkdir -p "$P"
: > "$P/v2_progress.txt"
log() { echo "[$(date '+%T')] $*" >> "$P/v2_progress.txt"; }

PRED_COMMON="--stage sft --do_predict --template qwen3_nothink --finetuning_type lora \
--predict_with_generate --cutoff_len 1024 --max_new_tokens 512 \
--per_device_eval_batch_size 8 --bf16 --flash_attn fa2 \
--overwrite_cache --overwrite_output_dir"

# ---------- 0) 基线：旧模型在同一评估集上 ----------
log "baseline(v1) predict START"
rm -rf "$P/v1_eval200"
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train $PRED_COMMON \
  --model_name_or_path "$BASE" \
  --adapter_name_or_path "$LF/saves/museum_f1/checkpoint-327" \
  --eval_dataset museum_eval200 \
  --output_dir "$P/v1_eval200" > "$P/v1_eval200.log" 2>&1
log "baseline(v1) predict EXIT=$?"

# ---------- 1) 训练 v2 ----------
log "v2 train START (r=64, alpha=128, epoch=8, bs2x8, grad_ckpt)"
rm -rf "$LF/saves/museum_v2_f1"
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train \
  --stage sft --do_train --do_eval \
  --model_name_or_path "$BASE" \
  --template qwen3_nothink \
  --dataset museum_f1_tr \
  --eval_dataset museum_eval200 \
  --finetuning_type lora \
  --lora_rank 64 --lora_alpha 128 --lora_dropout 0.05 --lora_target all \
  --cutoff_len 1024 \
  --learning_rate 1e-4 --num_train_epochs 8 \
  --lr_scheduler_type cosine --warmup_ratio 0.1 \
  --per_device_train_batch_size 2 --gradient_accumulation_steps 8 \
  --gradient_checkpointing true \
  --bf16 --flash_attn fa2 \
  --eval_strategy steps --eval_steps 100 \
  --save_strategy steps --save_steps 200 --save_total_limit 2 \
  --logging_steps 20 --overwrite_cache --overwrite_output_dir \
  --output_dir "$LF/saves/museum_v2_f1" > "$P/v2_train.log" 2>&1
log "v2 train EXIT=$?"

# ---------- 2) 评估 v2 ----------
log "v2 predict START"
rm -rf "$P/v2_eval200"
CUDA_VISIBLE_DEVICES=0 llamafactory-cli train $PRED_COMMON \
  --model_name_or_path "$BASE" \
  --adapter_name_or_path "$LF/saves/museum_v2_f1" \
  --eval_dataset museum_eval200 \
  --output_dir "$P/v2_eval200" > "$P/v2_eval200.log" 2>&1
log "v2 predict EXIT=$?"

log "ALL_DONE"
touch "$P/v2_all.done"
