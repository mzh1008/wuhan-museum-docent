#!/bin/bash
# 诊断：用【训练集内】的数据测（这些出处的知识模型学过）
# 对照 OOF（留出出处的知识模型从未见过）→ 结果 ≈0%
set -u
LF=/mnt/workspace/LLaMA-Factory
P=/mnt/workspace/predict
cd "$LF" || exit 1
mkdir -p "$P"
rm -rf "$P/train_test"

CUDA_VISIBLE_DEVICES=0 llamafactory-cli train \
  --stage sft --do_predict --template qwen3_nothink --finetuning_type lora \
  --model_name_or_path /mnt/workspace/models/Qwen3-4B-Instruct-2507 \
  --adapter_name_or_path "$LF/saves/museum_f1/checkpoint-327" \
  --eval_dataset museum_f1_tr \
  --predict_with_generate --cutoff_len 1024 --max_new_tokens 512 \
  --per_device_eval_batch_size 8 --bf16 --flash_attn fa2 \
  --max_samples 100 \
  --output_dir "$P/train_test" > "$P/train_test.log" 2>&1

echo $? > "$P/train_test.done"
