#!/bin/bash

##############################################
# Stock Data Analysis - 上传并部署脚本
# 在本地机器上运行，自动上传代码并部署
##############################################

# 配置
SERVER_IP="47.236.254.62"
SSH_PORT="22"
SSH_USER="root"  # 或者您的SSH用户名

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}"
echo "========================================="
echo "  Stock Data Analysis 一键部署"
echo "========================================="
echo -e "${NC}"
echo "服务器: $SSH_USER@$SERVER_IP:$SSH_PORT"
echo ""

# 检查是否在项目目录
if [ ! -f "app.py" ]; then
    echo -e "${RED}❌ 错误: 请在项目根目录运行此脚本${NC}"
    echo "当前目录应包含 app.py 文件"
    exit 1
fi

echo -e "${GREEN}✓ 项目目录检查通过${NC}"

# 步骤1: 压缩项目文件
echo -e "\n${BLUE}[1/4] 压缩项目文件...${NC}"

# 排除不需要的文件
tar -czf /tmp/stock-analysis-deploy.tar.gz \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='node_modules' \
    --exclude='*.log' \
    --exclude='.env' \
    --exclude='logs' \
    .

echo -e "${GREEN}✓ 项目文件压缩完成${NC}"

# 步骤2: 上传到服务器
echo -e "\n${BLUE}[2/4] 上传文件到服务器...${NC}"

scp -P $SSH_PORT /tmp/stock-analysis-deploy.tar.gz $SSH_USER@$SERVER_IP:/tmp/

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ 文件上传成功${NC}"
else
    echo -e "${RED}❌ 文件上传失败${NC}"
    exit 1
fi

# 步骤3: 在服务器上解压
echo -e "\n${BLUE}[3/4] 解压文件...${NC}"

ssh -p $SSH_PORT $SSH_USER@$SERVER_IP << 'ENDSSH'
mkdir -p /root/stock-data-analysis
cd /root/stock-data-analysis
tar -xzf /tmp/stock-analysis-deploy.tar.gz
rm /tmp/stock-analysis-deploy.tar.gz
echo "文件解压完成"
ENDSSH

echo -e "${GREEN}✓ 文件解压成功${NC}"

# 步骤4: 执行部署脚本
echo -e "\n${BLUE}[4/4] 执行自动部署脚本...${NC}"
echo -e "${YELLOW}这可能需要几分钟时间，请耐心等待...${NC}"
echo ""

ssh -p $SSH_PORT $SSH_USER@$SERVER_IP 'bash /root/stock-data-analysis/auto-deploy.sh'

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}"
    echo "========================================="
    echo "  🎉 部署完成！"
    echo "========================================="
    echo -e "${NC}"
    echo ""
    echo "您的应用已成功部署到: http://finai.icu"
    echo ""
    echo "接下来的步骤："
    echo "1. SSH登录服务器配置API密钥"
    echo "   ssh -p $SSH_PORT $SSH_USER@$SERVER_IP"
    echo ""
    echo "2. 编辑环境变量文件"
    echo "   sudo nano /var/www/stock-analysis/.env"
    echo ""
    echo "3. 重启服务使配置生效"
    echo "   sudo systemctl restart stockanalysis.service"
    echo ""
else
    echo -e "\n${RED}❌ 部署过程中出现错误${NC}"
    echo "请检查服务器日志"
fi

# 清理本地临时文件
rm -f /tmp/stock-analysis-deploy.tar.gz
