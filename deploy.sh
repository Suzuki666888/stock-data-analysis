#!/bin/bash

echo "========================================="
echo "Stock Data Analysis - 快速部署脚本"
echo "========================================="
echo ""

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then 
    echo "❌ 请使用sudo运行此脚本"
    echo "用法: sudo bash deploy.sh"
    exit 1
fi

# 获取实际用户（即使使用了sudo）
REAL_USER=${SUDO_USER:-$USER}
REAL_HOME=$(eval echo ~$REAL_USER)

echo "👤 安装用户: $REAL_USER"
echo "📁 用户目录: $REAL_HOME"
echo ""

# 步骤1: 更新系统
echo "📦 步骤1/8: 更新系统..."
apt update && apt upgrade -y

# 步骤2: 安装基础软件
echo "🔧 步骤2/8: 安装基础软件..."
apt install -y python3 python3-pip python3-venv git curl
apt install -y postgresql postgresql-contrib
apt install -y nginx
apt install -y build-essential libpq-dev

# 步骤3: 创建应用目录
echo "📂 步骤3/8: 准备应用目录..."
APP_DIR="$REAL_HOME/stock-data-analysis"

if [ ! -d "$APP_DIR" ]; then
    echo "⚠️  应用目录不存在"
    echo "请先将代码上传到 $APP_DIR"
    echo "或使用 git clone https://github.com/Suzuki666888/stock-data-analysis.git $APP_DIR"
    exit 1
fi

cd "$APP_DIR"

# 步骤4: 创建Python虚拟环境
echo "🐍 步骤4/8: 创建Python虚拟环境..."
sudo -u $REAL_USER python3 -m venv venv
sudo -u $REAL_USER venv/bin/pip install --upgrade pip

# 步骤5: 安装Python依赖
echo "📚 步骤5/8: 安装Python依赖..."
cat > /tmp/requirements.txt << 'EOF'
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

sudo -u $REAL_USER venv/bin/pip install -r /tmp/requirements.txt
rm /tmp/requirements.txt

# 步骤6: 配置PostgreSQL
echo "🗄️  步骤6/8: 配置PostgreSQL..."
read -p "输入数据库用户名 [stockapp]: " DB_USER
DB_USER=${DB_USER:-stockapp}

read -sp "输入数据库密码: " DB_PASSWORD
echo ""

if [ -z "$DB_PASSWORD" ]; then
    echo "❌ 数据库密码不能为空"
    exit 1
fi

# 创建数据库和用户
sudo -u postgres psql << EOF
CREATE DATABASE stockdata;
CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE stockdata TO $DB_USER;
\q
EOF

echo "✅ 数据库创建成功"

# 步骤7: 创建环境变量文件
echo "🔐 步骤7/8: 配置环境变量..."

cat > "$APP_DIR/.env" << EOF
# 数据库配置
DATABASE_URL=postgresql://$DB_USER:$DB_PASSWORD@localhost/stockdata
PGHOST=localhost
PGPORT=5432
PGUSER=$DB_USER
PGPASSWORD=$DB_PASSWORD
PGDATABASE=stockdata

# API密钥（请手动填写）
DEEPSEEK_API_KEY=your-deepseek-api-key-here
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-api-key-here

# Stripe配置（如需支付功能，请手动填写）
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# 应用配置
SESSION_SECRET=$(openssl rand -hex 32)
ENVIRONMENT=production
EOF

chown $REAL_USER:$REAL_USER "$APP_DIR/.env"
chmod 600 "$APP_DIR/.env"

echo "✅ 环境变量文件已创建: $APP_DIR/.env"
echo "⚠️  请编辑 .env 文件，填写您的 API 密钥"

# 步骤8: 创建systemd服务
echo "⚙️  步骤8/8: 创建systemd服务..."

# 主应用服务
cat > /etc/systemd/system/stockanalysis.service << EOF
[Unit]
Description=Stock Data Analysis - Streamlit Application
After=network.target postgresql.service

[Service]
Type=simple
User=$REAL_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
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
User=$REAL_USER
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

# 创建日志目录
mkdir -p "$APP_DIR/logs"
chown -R $REAL_USER:$REAL_USER "$APP_DIR/logs"

# 重新加载systemd
systemctl daemon-reload

echo "✅ systemd服务已创建"

# 初始化数据库
echo ""
echo "🗄️  初始化数据库..."
read -p "是否现在初始化数据库？(y/n) [y]: " INIT_DB
INIT_DB=${INIT_DB:-y}

if [ "$INIT_DB" = "y" ] || [ "$INIT_DB" = "Y" ]; then
    sudo -u $REAL_USER bash << EOF
cd $APP_DIR
source venv/bin/activate
export DATABASE_URL="postgresql://$DB_USER:$DB_PASSWORD@localhost/stockdata"
python init_database.py
EOF
    echo "✅ 数据库初始化完成"
fi

# 启动服务
echo ""
echo "🚀 启动服务..."
systemctl enable stockanalysis.service stockanalysis-webhook.service
systemctl start stockanalysis.service stockanalysis-webhook.service

sleep 3

# 检查服务状态
echo ""
echo "📊 检查服务状态..."
systemctl --no-pager status stockanalysis.service | head -n 10
echo ""
systemctl --no-pager status stockanalysis-webhook.service | head -n 10

echo ""
echo "========================================="
echo "✅ 基础部署完成！"
echo "========================================="
echo ""
echo "接下来的步骤："
echo ""
echo "1. 编辑环境变量文件，填写API密钥："
echo "   sudo nano $APP_DIR/.env"
echo ""
echo "2. 配置Nginx反向代理（参考 DEPLOYMENT_GUIDE.md）"
echo ""
echo "3. 配置HTTPS证书（推荐）："
echo "   sudo apt install certbot python3-certbot-nginx"
echo "   sudo certbot --nginx -d your-domain.com"
echo ""
echo "4. 查看应用日志："
echo "   sudo journalctl -u stockanalysis.service -f"
echo ""
echo "5. 应用当前运行在端口 8501"
echo "   本地测试: curl http://localhost:8501"
echo ""
echo "详细文档: $APP_DIR/DEPLOYMENT_GUIDE.md"
echo "========================================="
