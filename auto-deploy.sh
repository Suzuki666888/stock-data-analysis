#!/bin/bash

##############################################
# Stock Data Analysis - 自动化部署脚本
# 服务器IP: 47.236.254.62
# 域名: finai.icu
# 系统: Ubuntu 20.04+
##############################################

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置变量
DOMAIN="finai.icu"
SERVER_IP="47.236.254.62"
APP_DIR="/var/www/stock-analysis"
APP_USER="stockapp"
DB_NAME="stockdata"
DB_USER="stockapp"

echo -e "${BLUE}"
echo "========================================="
echo "  Stock Data Analysis 自动部署脚本"
echo "========================================="
echo -e "${NC}"
echo "域名: $DOMAIN"
echo "服务器IP: $SERVER_IP"
echo "安装目录: $APP_DIR"
echo ""

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}❌ 请使用root用户或sudo运行此脚本${NC}"
    echo "用法: sudo bash auto-deploy.sh"
    exit 1
fi

echo -e "${GREEN}✓ 权限检查通过${NC}"

# 步骤1: 更新系统
echo -e "\n${BLUE}[1/12] 更新系统...${NC}"
apt update -qq && apt upgrade -y -qq
echo -e "${GREEN}✓ 系统更新完成${NC}"

# 步骤2: 安装基础软件
echo -e "\n${BLUE}[2/12] 安装基础软件...${NC}"
apt install -y -qq software-properties-common curl wget git unzip
apt install -y -qq python3 python3-pip python3-venv
apt install -y -qq build-essential libpq-dev
echo -e "${GREEN}✓ 基础软件安装完成${NC}"

# 步骤3: 安装PostgreSQL
echo -e "\n${BLUE}[3/12] 安装PostgreSQL...${NC}"
apt install -y -qq postgresql postgresql-contrib
systemctl enable postgresql
systemctl start postgresql
echo -e "${GREEN}✓ PostgreSQL安装完成${NC}"

# 步骤4: 安装Nginx
echo -e "\n${BLUE}[4/12] 安装Nginx...${NC}"
apt install -y -qq nginx
systemctl enable nginx
echo -e "${GREEN}✓ Nginx安装完成${NC}"

# 步骤5: 创建应用用户
echo -e "\n${BLUE}[5/12] 创建应用用户...${NC}"
if id "$APP_USER" &>/dev/null; then
    echo -e "${YELLOW}⚠ 用户 $APP_USER 已存在${NC}"
else
    useradd -m -s /bin/bash $APP_USER
    echo -e "${GREEN}✓ 用户 $APP_USER 创建成功${NC}"
fi

# 步骤6: 创建应用目录并复制代码
echo -e "\n${BLUE}[6/12] 设置应用目录...${NC}"
mkdir -p $APP_DIR
cp -r /root/stock-data-analysis/* $APP_DIR/ 2>/dev/null || cp -r ~/stock-data-analysis/* $APP_DIR/ 2>/dev/null || true
chown -R $APP_USER:$APP_USER $APP_DIR
echo -e "${GREEN}✓ 应用目录设置完成${NC}"

# 步骤7: 配置PostgreSQL数据库
echo -e "\n${BLUE}[7/12] 配置数据库...${NC}"

# 生成随机数据库密码
DB_PASSWORD=$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-25)

# 创建数据库和用户
sudo -u postgres psql << EOF > /dev/null 2>&1
DROP DATABASE IF EXISTS $DB_NAME;
DROP USER IF EXISTS $DB_USER;
CREATE DATABASE $DB_NAME;
CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
ALTER DATABASE $DB_NAME OWNER TO $DB_USER;
\c $DB_NAME
GRANT ALL ON SCHEMA public TO $DB_USER;
EOF

echo -e "${GREEN}✓ 数据库创建成功${NC}"
echo -e "${YELLOW}数据库密码: $DB_PASSWORD${NC}"

# 步骤8: 创建Python虚拟环境并安装依赖
echo -e "\n${BLUE}[8/12] 安装Python依赖...${NC}"
cd $APP_DIR

sudo -u $APP_USER python3 -m venv venv
sudo -u $APP_USER venv/bin/pip install --upgrade pip -qq

# 创建requirements.txt
cat > /tmp/requirements-deploy.txt << 'EOF'
streamlit>=1.28.0
yfinance>=0.2.28
plotly>=5.17.0
pandas>=2.1.0
numpy>=1.24.0
psycopg2-binary>=2.9.7
werkzeug>=3.0.0
flask>=3.0.0
stripe>=7.0.0
python-dotenv>=1.0.0
EOF

sudo -u $APP_USER venv/bin/pip install -r /tmp/requirements-deploy.txt -qq
rm /tmp/requirements-deploy.txt
echo -e "${GREEN}✓ Python依赖安装完成${NC}"

# 步骤9: 配置环境变量
echo -e "\n${BLUE}[9/12] 配置环境变量...${NC}"

# 生成SESSION_SECRET
SESSION_SECRET=$(openssl rand -hex 32)

cat > $APP_DIR/.env << EOF
# 数据库配置
DATABASE_URL=postgresql://$DB_USER:$DB_PASSWORD@localhost/$DB_NAME
PGHOST=localhost
PGPORT=5432
PGUSER=$DB_USER
PGPASSWORD=$DB_PASSWORD
PGDATABASE=$DB_NAME

# API密钥（需要手动填写）
DEEPSEEK_API_KEY=your-deepseek-api-key-here
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-api-key-here

# Stripe配置（可选）
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# 应用配置
SESSION_SECRET=$SESSION_SECRET
ENVIRONMENT=production
EOF

chown $APP_USER:$APP_USER $APP_DIR/.env
chmod 600 $APP_DIR/.env
echo -e "${GREEN}✓ 环境变量配置完成${NC}"

# 步骤10: 初始化数据库
echo -e "\n${BLUE}[10/12] 初始化数据库表结构...${NC}"
cd $APP_DIR
sudo -u $APP_USER bash << INITDB
source venv/bin/activate
export DATABASE_URL="postgresql://$DB_USER:$DB_PASSWORD@localhost/$DB_NAME"
python init_database.py
INITDB
echo -e "${GREEN}✓ 数据库初始化完成${NC}"

# 创建日志目录
mkdir -p $APP_DIR/logs
chown -R $APP_USER:$APP_USER $APP_DIR/logs

# 步骤11: 创建systemd服务
echo -e "\n${BLUE}[11/12] 配置系统服务...${NC}"

# 主应用服务
cat > /etc/systemd/system/stockanalysis.service << EOF
[Unit]
Description=Stock Data Analysis - Streamlit Application
After=network.target postgresql.service

[Service]
Type=simple
User=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/streamlit run app.py --server.port 8501 --server.address 127.0.0.1 --server.headless true
Restart=always
RestartSec=10
StandardOutput=append:$APP_DIR/logs/streamlit.log
StandardError=append:$APP_DIR/logs/streamlit-error.log

[Install]
WantedBy=multi-user.target
EOF

# Webhook服务
cat > /etc/systemd/system/stockanalysis-webhook.service << EOF
[Unit]
Description=Stock Data Analysis - Stripe Webhook Server
After=network.target postgresql.service

[Service]
Type=simple
User=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/python webhook_server.py
Restart=always
RestartSec=10
StandardOutput=append:$APP_DIR/logs/webhook.log
StandardError=append:$APP_DIR/logs/webhook-error.log

[Install]
WantedBy=multi-user.target
EOF

# 重新加载systemd并启动服务
systemctl daemon-reload
systemctl enable stockanalysis.service stockanalysis-webhook.service
systemctl start stockanalysis.service stockanalysis-webhook.service

echo -e "${GREEN}✓ 系统服务配置完成${NC}"

# 等待应用启动
echo -e "\n${YELLOW}⏳ 等待应用启动...${NC}"
sleep 5

# 步骤12: 配置Nginx
echo -e "\n${BLUE}[12/12] 配置Nginx反向代理...${NC}"

cat > /etc/nginx/sites-available/stockanalysis << 'NGINXCONF'
server {
    listen 80;
    server_name finai.icu www.finai.icu;

    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # 主应用 - Streamlit
    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        
        # WebSocket支持
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # 标准代理头
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 禁用缓冲
        proxy_buffering off;
        proxy_redirect off;
        
        # 超时设置
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # Stripe Webhook
    location /webhook/stripe {
        proxy_pass http://127.0.0.1:5001/webhook/stripe;
        proxy_http_version 1.1;
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /webhook/health {
        proxy_pass http://127.0.0.1:5001/health;
    }
}
NGINXCONF

# 启用站点
ln -sf /etc/nginx/sites-available/stockanalysis /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# 测试Nginx配置
nginx -t

# 重启Nginx
systemctl restart nginx

echo -e "${GREEN}✓ Nginx配置完成${NC}"

# 配置防火墙
echo -e "\n${BLUE}配置防火墙...${NC}"
ufw --force enable
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
echo -e "${GREEN}✓ 防火墙配置完成${NC}"

# 安装SSL证书
echo -e "\n${BLUE}安装SSL证书...${NC}"
apt install -y -qq certbot python3-certbot-nginx

echo -e "${YELLOW}"
echo "========================================="
echo "准备获取SSL证书..."
echo "========================================="
echo -e "${NC}"
echo "域名: $DOMAIN"
echo "请确保域名已正确解析到: $SERVER_IP"
echo ""
read -p "域名已解析？按回车继续，或输入 'skip' 跳过SSL配置: " SSL_CONFIRM

if [ "$SSL_CONFIRM" != "skip" ]; then
    read -p "请输入您的邮箱地址: " EMAIL
    certbot --nginx -d $DOMAIN -d www.$DOMAIN --non-interactive --agree-tos --email $EMAIL --redirect
    echo -e "${GREEN}✓ SSL证书安装成功${NC}"
else
    echo -e "${YELLOW}⚠ 跳过SSL配置，您可以稍后手动配置${NC}"
fi

# 检查服务状态
echo -e "\n${BLUE}检查服务状态...${NC}"
sleep 2

if systemctl is-active --quiet stockanalysis.service; then
    echo -e "${GREEN}✓ Streamlit应用运行中${NC}"
else
    echo -e "${RED}✗ Streamlit应用未运行${NC}"
fi

if systemctl is-active --quiet stockanalysis-webhook.service; then
    echo -e "${GREEN}✓ Webhook服务运行中${NC}"
else
    echo -e "${RED}✗ Webhook服务未运行${NC}"
fi

if systemctl is-active --quiet nginx; then
    echo -e "${GREEN}✓ Nginx运行中${NC}"
else
    echo -e "${RED}✗ Nginx未运行${NC}"
fi

# 完成
echo -e "\n${GREEN}"
echo "========================================="
echo "  🎉 部署完成！"
echo "========================================="
echo -e "${NC}"
echo ""
echo "📊 应用信息:"
echo "  - 访问地址: http://$DOMAIN"
echo "  - HTTPS地址: https://$DOMAIN (如已配置SSL)"
echo "  - IP访问: http://$SERVER_IP"
echo ""
echo "🔐 数据库信息:"
echo "  - 数据库名: $DB_NAME"
echo "  - 用户名: $DB_USER"
echo "  - 密码: $DB_PASSWORD"
echo ""
echo "⚠️  重要提醒:"
echo "  1. 请编辑环境变量文件，填写API密钥:"
echo "     sudo nano $APP_DIR/.env"
echo ""
echo "  2. 填写后重启服务:"
echo "     sudo systemctl restart stockanalysis.service"
echo ""
echo "  3. 查看日志:"
echo "     sudo journalctl -u stockanalysis.service -f"
echo ""
echo "  4. 数据库密码已保存到:"
echo "     $APP_DIR/.db_credentials"
echo ""
echo "📚 详细文档: $APP_DIR/DEPLOYMENT_GUIDE.md"
echo ""
echo "========================================="

# 保存数据库凭据
cat > $APP_DIR/.db_credentials << EOF
数据库凭据
====================
数据库名: $DB_NAME
用户名: $DB_USER
密码: $DB_PASSWORD
连接字符串: postgresql://$DB_USER:$DB_PASSWORD@localhost/$DB_NAME
EOF

chmod 600 $APP_DIR/.db_credentials
chown $APP_USER:$APP_USER $APP_DIR/.db_credentials

echo -e "${GREEN}✓ 数据库凭据已保存到 $APP_DIR/.db_credentials${NC}"
echo ""
echo "祝您使用愉快！ 🚀"
