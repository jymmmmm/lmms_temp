Task_Name="mimovl_RL"
LOG_DIR="/home/ma-user/work/haozhe/yiming/lmms-eval/logs"

# FINAL_RUN_NAME="/home/ma-user/work/haozhe/yiming/verl_new/verl/checkpoints/vlm-reasoner1_difficulty_3_qwen2_5_7b/global_step_200/actor/merged_hf_model"
FINAL_RUN_NAME="/home/ma-user/work/haozhe/yiming/verl_new/verl/checkpoints/vlm-fixed-onpolicy-6_difficulty_3_fixed/global_step_100/actor/huggingface"

export HF_ENDPOINT=https://hf-mirror.com

export MLP_WORKER_0_PORT=2591 
export HF_HOME="/home/ma-user/work/haozhe/yiming/data/huggingface_cache"
export OPENAI_API_KEY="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"
# export HF_TOKEN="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"


CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 accelerate launch \
    --multi_gpu \
    --num_processes 8 \
    --mixed_precision fp16 \
    -m lmms_eval \
    --model qwen2_5_vl \
    --model_args pretrained=${FINAL_RUN_NAME} \
    --tasks  mmmu_pro_standard_cot\
    --batch_size 4 \
    --log_samples \
    --log_samples_suffix ${Task_Name} \
    --output_path ${LOG_DIR} \
