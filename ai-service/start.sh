#!/bin/bash
# AI服务启动脚本

# 激活conda环境
source ~/miniconda3/etc/profile.d/conda.sh
conda activate ai-netdisk

# 设置HuggingFace镜像
export HF_ENDPOINT=https://hf-mirror.com

# 进入项目目录
cd /mnt/d/dcloud-aipan-master/ai-service

# 启动服务
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload