#!/bin/bash
# pip3 install vllm
# pip3 install qwen_vl_utils
# cd ~/prod/lmms-eval-public
# pip3 install -e .

export VLLM_WORKER_MULTIPROC_METHOD=spawn
export NCCL_BLOCKING_WAIT=1
export NCCL_TIMEOUT=18000000
export NCCL_DEBUG=DEBUG
export HF_HOME="/home/ma-user/work/haozhe/yiming/data/huggingface_cache"
export HF_ENDPOINT=https://hf-mirror.com
export HF_TOKEN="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"




CUDA_VISIBLE_DEVICES=0,1 python3 -m lmms_eval \
--model vllm \
--model_args model_version="/home/ma-user/work/haozhe/yiming/verl_new/verl/checkpoints/vlm-fixed-onpolicy-mimovl-bsz32_difficulty_3_fixed/global_step_200/actor/huggingface",tensor_parallel_size=2 \
--tasks mathverse_testmini \
--batch_size 32 \
--log_samples \
--log_samples_suffix vllm_model1 \
--output_path "/home/ma-user/work/haozhe/yiming/lmms-eval/logs_model1" \
--predict_only &

CUDA_VISIBLE_DEVICES=2,3 python3 -m lmms_eval \
--model vllm \
--model_args model_version="/home/ma-user/work/haozhe/yiming/data/mimovl",tensor_parallel_size=2 \
--tasks mathverse_testmini \
--batch_size 32 \
--log_samples \
--log_samples_suffix vllm_model2 \
--output_path "/home/ma-user/work/haozhe/yiming/lmms-eval/logs_model2" \
--predict_only &

# 等待两个任务完成
wait
echo "两个评估任务都已完成"