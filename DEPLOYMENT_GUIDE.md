# Stock Data Analysis - 云服务器部署指南

本指南详细说明如何在 Ubuntu 云服务器上部署 Stock Data Analysis 应用。

## 📋 目录

- [系统要求](#系统要求)
- [准备工作](#准备工作)
- [步骤1：服务器基础环境配置](#步骤1服务器基础环境配置)
- [步骤2：部署应用代码](#步骤2部署应用代码)
- [步骤3：配置PostgreSQL数据库](#步骤3配置postgresql数据库)
- [步骤4：配置环境变量](#步骤4配置环境变量)
- [步骤5：配置Systemd服务](#步骤5配置systemd服务)
- [步骤6：配置Nginx反向代理](#步骤6配置nginx反向代理)
- [步骤7：配置HTTPS（可选）](#步骤7配置https可选)
- [步骤8：Stripe Webhook配置](#步骤8stripe-webhook配置)
- [测试与验证](#测试与验证)
- [常见问题](#常见问题)
- [维护与监控](#维护与监控)

---

## 系统要求

### 服务器配置
- **操作系统**: Ubuntu 20.04 LTS 或更高版本
- **CPU**: 最低2核心，推荐4核心
- **内存**: 最低4GB，推荐8GB
- **存储**: 最低20GB SSD
- **网络**: 公网IP地址

### 软件要求
- Python 3.10 或更高版本
- PostgreSQL 14 或更高版本
- Nginx 1.18 或更高版本
- Git

---

## 准备工作

### 1. 获取必要的API密钥

在部署前准备好以下API密钥：

- **DeepSeek API Key**: 用于AI功能
  - 获取地址: https://platform.deepseek.com/
  
- **Alpha Vantage API Key** (可选): 用于高级数据分析
  - 获取地址: https://www.alphavantage.co/support/#api-key

- **Stripe Keys** (如需支付功能):
  - Secret Key
  - Publishable Key
  - Webhook Secret
  - 获取地址: https://dashboard.stripe.com/apikeys

### 2. 准备域名（推荐）

如果您有域名，请将其A记录指向您的服务器IP地址。

---

## 步骤1：服务器基础环境配置

### 1.1 更新系统

```bash
# 以root或sudo用户登录服务器
sudo apt update && sudo apt upgrade -y
```

### 1.2 安装必要软件

```bash
# 安装Python 3和基础工具
sudo apt install -y python3 python3-pip python3-venv git curl

# 安装PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# 安装Nginx
sudo apt install -y nginx

# 安装其他依赖
sudo apt install -y build-essential libpq-dev
```

### 1.3 创建应用用户（推荐）

```bash
# 创建专用用户用于运行应用
sudo useradd -m -s /bin/bash stockapp
sudo passwd stockapp  # 设置密码

# 切换到应用用户
sudo su - stockapp
```

---

## 步骤2：部署应用代码

### 2.1 下载代码

```bash
# 在应用用户的home目录下
cd ~

# 从GitHub克隆仓库
git clone https://github.com/Suzuki666888/stock-data-analysis.git
cd stock-data-analysis

# 或者如果代码已经在本地，使用scp上传
# 在本地机器上执行：
# scp -r /path/to/stock-data-analysis stockapp@your-server-ip:~/
```

### 2.2 创建Python虚拟环境

```bash
# 在项目目录下创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

### 2.3 安装Python依赖

创建 `requirements.txt` 文件：

```bash
cat > requirements.txt << 'EOF'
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
```

安装依赖：

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.4 创建必要的目录结构

```bash
# 确保必要的目录存在
mkdir -p .streamlit
mkdir -p logs
mkdir -p attached_assets
```

---

## 步骤3：配置PostgreSQL数据库

### 3.1 创建数据库和用户

```bash
# 切换到postgres用户
sudo -u postgres psql

# 在PostgreSQL命令行中执行：
CREATE DATABASE stockdata;
CREATE USER stockapp WITH PASSWORD 'your-secure-password';
GRANT ALL PRIVILEGES ON DATABASE stockdata TO stockapp;
\q
```

### 3.2 配置PostgreSQL允许本地连接

编辑 PostgreSQL 配置：

```bash
sudo nano /etc/postgresql/14/main/pg_hba.conf
```

确保包含以下行：

```
# TYPE  DATABASE        USER            ADDRESS                 METHOD
local   all             stockapp                                md5
host    stockdata       stockapp        127.0.0.1/32            md5
```

重启PostgreSQL：

```bash
sudo systemctl restart postgresql
```

### 3.3 初始化数据库表

```bash
# 回到应用目录
cd ~/stock-data-analysis

# 激活虚拟环境（如果还未激活）
source venv/bin/activate

# 设置临时环境变量
export DATABASE_URL="postgresql://stockapp:your-secure-password@localhost/stockdata"

# 运行初始化脚本
python init_database.py
```

---

## 步骤4：配置环境变量

### 4.1 创建环境变量文件

```bash
# 在应用目录创建 .env 文件
cd ~/stock-data-analysis
nano .env
```

添加以下内容（替换为您的实际值）：

```bash
# 数据库配置
DATABASE_URL=postgresql://stockapp:your-secure-password@localhost/stockdata
PGHOST=localhost
PGPORT=5432
PGUSER=stockapp
PGPASSWORD=your-secure-password
PGDATABASE=stockdata

# API密钥
DEEPSEEK_API_KEY=your-deepseek-api-key
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-api-key

# Stripe配置（如需支付功能）
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# 应用配置
SESSION_SECRET=your-random-secret-key-min-32-chars
ENVIRONMENT=production
```

### 4.2 保护环境变量文件

```bash
chmod 600 .env
```

---

## 步骤5：配置Systemd服务

### 5.1 创建Streamlit应用服务

```bash
sudo nano /etc/systemd/system/stockanalysis.service
```

添加以下内容（替换用户名和路径）：

```ini
[Unit]
Description=Stock Data Analysis - Streamlit Application
After=network.target postgresql.service

[Service]
Type=simple
User=stockapp
WorkingDirectory=/home/stockapp/stock-data-analysis
Environment="PATH=/home/stockapp/stock-data-analysis/venv/bin"
EnvironmentFile=/home/stockapp/stock-data-analysis/.env
ExecStart=/home/stockapp/stock-data-analysis/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
Restart=always
RestartSec=10
StandardOutput=append:/home/stockapp/stock-data-analysis/logs/streamlit.log
StandardError=append:/home/stockapp/stock-data-analysis/logs/streamlit-error.log

[Install]
WantedBy=multi-user.target
```

### 5.2 创建Stripe Webhook服务（如需支付功能）

```bash
sudo nano /etc/systemd/system/stockanalysis-webhook.service
```

添加以下内容：

```ini
[Unit]
Description=Stock Data Analysis - Stripe Webhook Server
After=network.target postgresql.service

[Service]
Type=simple
User=stockapp
WorkingDirectory=/home/stockapp/stock-data-analysis
Environment="PATH=/home/stockapp/stock-data-analysis/venv/bin"
EnvironmentFile=/home/stockapp/stock-data-analysis/.env
ExecStart=/home/stockapp/stock-data-analysis/venv/bin/python webhook_server.py
Restart=always
RestartSec=10
StandardOutput=append:/home/stockapp/stock-data-analysis/logs/webhook.log
StandardError=append:/home/stockapp/stock-data-analysis/logs/webhook-error.log

[Install]
WantedBy=multi-user.target
```

### 5.3 启用并启动服务

```bash
# 重新加载systemd配置
sudo systemctl daemon-reload

# 启用开机自启
sudo systemctl enable stockanalysis.service
sudo systemctl enable stockanalysis-webhook.service

# 启动服务
sudo systemctl start stockanalysis.service
sudo systemctl start stockanalysis-webhook.service

# 检查服务状态
sudo systemctl status stockanalysis.service
sudo systemctl status stockanalysis-webhook.service
```

---

## 步骤6：配置Nginx反向代理

### 6.1 创建Nginx配置文件

```bash
sudo nano /etc/nginx/sites-available/stockanalysis
```

添加以下内容（替换 `your-domain.com` 为您的域名或IP）：

```nginx
# HTTP配置
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # 主应用 - Streamlit
    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        
        # WebSocket支持（Streamlit必需）
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # 标准代理头
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 禁用缓冲以支持实时更新
        proxy_buffering off;
        proxy_redirect off;
        
        # 超时设置
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
    
    # Stripe Webhook端点
    location /webhook/stripe {
        proxy_pass http://127.0.0.1:5001/webhook/stripe;
        proxy_http_version 1.1;
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Webhook健康检查
    location /webhook/health {
        proxy_pass http://127.0.0.1:5001/health;
    }
}
```

### 6.2 启用站点配置

```bash
# 创建软链接
sudo ln -s /etc/nginx/sites-available/stockanalysis /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 如果测试通过，重启Nginx
sudo systemctl restart nginx
```

### 6.3 配置防火墙

```bash
# 允许HTTP和HTTPS
sudo ufw allow 'Nginx Full'

# 允许SSH（重要！）
sudo ufw allow OpenSSH

# 启用防火墙
sudo ufw enable

# 检查状态
sudo ufw status
```

---

## 步骤7：配置HTTPS（可选但推荐）

### 7.1 安装Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
```

### 7.2 获取SSL证书

```bash
# 替换为您的域名和邮箱
sudo certbot --nginx -d your-domain.com -d www.your-domain.com --email your-email@example.com --agree-tos
```

### 7.3 测试自动续期

```bash
sudo certbot renew --dry-run
```

证书将自动每90天续期。

---

## 步骤8：Stripe Webhook配置

如果您使用支付功能，需要在Stripe中配置Webhook：

### 8.1 在Stripe Dashboard配置

1. 登录 [Stripe Dashboard](https://dashboard.stripe.com/)
2. 导航到 **Developers** > **Webhooks**
3. 点击 **Add endpoint**
4. 输入端点URL:
   - HTTP: `http://your-domain.com/webhook/stripe`
   - HTTPS: `https://your-domain.com/webhook/stripe`
5. 选择要监听的事件:
   - `checkout.session.completed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
6. 添加端点后，复制 **Signing secret** (whsec_xxx)
7. 将此secret添加到 `.env` 文件的 `STRIPE_WEBHOOK_SECRET` 变量

### 8.2 重启Webhook服务

```bash
sudo systemctl restart stockanalysis-webhook.service
```

---

## 测试与验证

### 测试主应用

```bash
# 访问应用
curl http://your-domain.com

# 或在浏览器中打开
# http://your-domain.com
# 或 https://your-domain.com（如果配置了HTTPS）
```

### 测试Webhook服务

```bash
# 健康检查
curl http://your-domain.com/webhook/health
```

### 查看服务日志

```bash
# Streamlit应用日志
sudo journalctl -u stockanalysis.service -f

# 或查看文件日志
tail -f ~/stock-data-analysis/logs/streamlit.log

# Webhook服务日志
sudo journalctl -u stockanalysis-webhook.service -f
tail -f ~/stock-data-analysis/logs/webhook.log

# Nginx日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## 常见问题

### 1. 502 Bad Gateway错误

**原因**: Streamlit服务未运行或端口不正确

**解决方案**:
```bash
# 检查服务状态
sudo systemctl status stockanalysis.service

# 检查端口监听
sudo netstat -tulpn | grep 8501

# 重启服务
sudo systemctl restart stockanalysis.service
```

### 2. "Please wait..." 一直转圈

**原因**: WebSocket连接失败

**解决方案**:
- 检查Nginx配置中是否包含WebSocket支持（Upgrade和Connection头）
- 确保 `.streamlit/config.toml` 中 `enableCORS = false`

### 3. 数据库连接错误

**解决方案**:
```bash
# 测试数据库连接
psql -U stockapp -d stockdata -h localhost

# 检查PostgreSQL状态
sudo systemctl status postgresql

# 检查环境变量
sudo systemctl show stockanalysis.service | grep Environment
```

### 4. Stripe Webhook 400错误

**原因**: Webhook签名验证失败

**解决方案**:
- 确认 `STRIPE_WEBHOOK_SECRET` 正确
- 检查Stripe Dashboard中的端点URL是否正确
- 查看webhook服务日志获取详细错误

### 5. 内存不足

**解决方案**:
```bash
# 创建swap空间（如果服务器内存较小）
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# 使swap永久生效
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

---

## 维护与监控

### 定期维护任务

#### 1. 更新应用代码

```bash
# 切换到应用用户
sudo su - stockapp
cd ~/stock-data-analysis

# 拉取最新代码
git pull origin main

# 激活虚拟环境
source venv/bin/activate

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启服务
sudo systemctl restart stockanalysis.service
sudo systemctl restart stockanalysis-webhook.service
```

#### 2. 数据库备份

```bash
# 创建备份脚本
sudo nano /home/stockapp/backup-db.sh
```

添加内容：

```bash
#!/bin/bash
BACKUP_DIR="/home/stockapp/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
mkdir -p $BACKUP_DIR

pg_dump -U stockapp -d stockdata > $BACKUP_DIR/stockdata_$TIMESTAMP.sql

# 保留最近7天的备份
find $BACKUP_DIR -name "stockdata_*.sql" -mtime +7 -delete
```

设置权限并添加到crontab：

```bash
chmod +x /home/stockapp/backup-db.sh

# 添加每日凌晨2点自动备份
crontab -e
# 添加: 0 2 * * * /home/stockapp/backup-db.sh
```

#### 3. 日志轮转

```bash
# 创建logrotate配置
sudo nano /etc/logrotate.d/stockanalysis
```

添加内容：

```
/home/stockapp/stock-data-analysis/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0644 stockapp stockapp
}
```

### 监控服务健康

#### 创建简单的健康检查脚本

```bash
sudo nano /home/stockapp/health-check.sh
```

添加内容：

```bash
#!/bin/bash

# 检查Streamlit服务
if ! systemctl is-active --quiet stockanalysis.service; then
    echo "⚠️  Streamlit服务已停止，正在重启..."
    systemctl restart stockanalysis.service
fi

# 检查Webhook服务
if ! systemctl is-active --quiet stockanalysis-webhook.service; then
    echo "⚠️  Webhook服务已停止，正在重启..."
    systemctl restart stockanalysis-webhook.service
fi

# 检查Nginx
if ! systemctl is-active --quiet nginx; then
    echo "⚠️  Nginx已停止，正在重启..."
    systemctl restart nginx
fi

# 检查PostgreSQL
if ! systemctl is-active --quiet postgresql; then
    echo "⚠️  PostgreSQL已停止，正在重启..."
    systemctl restart postgresql
fi
```

设置定期执行：

```bash
chmod +x /home/stockapp/health-check.sh

# 每5分钟检查一次
(crontab -l 2>/dev/null; echo "*/5 * * * * /home/stockapp/health-check.sh >> /home/stockapp/logs/health-check.log 2>&1") | crontab -
```

### 性能优化建议

1. **启用Nginx缓存**（针对静态资源）
2. **配置PostgreSQL连接池**
3. **使用CDN分发静态资源**
4. **配置应用级缓存**（如Redis）
5. **监控资源使用情况**（CPU、内存、磁盘）

---

## 快速命令参考

```bash
# 服务管理
sudo systemctl start stockanalysis.service       # 启动主服务
sudo systemctl stop stockanalysis.service        # 停止主服务
sudo systemctl restart stockanalysis.service     # 重启主服务
sudo systemctl status stockanalysis.service      # 查看状态

# 日志查看
sudo journalctl -u stockanalysis.service -f     # 实时查看主服务日志
sudo journalctl -u stockanalysis-webhook.service -f  # 实时查看webhook日志
tail -f ~/stock-data-analysis/logs/streamlit.log     # 查看应用日志

# Nginx
sudo nginx -t                                    # 测试配置
sudo systemctl reload nginx                      # 重新加载配置
sudo systemctl restart nginx                     # 重启Nginx

# 数据库
psql -U stockapp -d stockdata                   # 连接数据库
pg_dump -U stockapp stockdata > backup.sql      # 备份数据库
```

---

## 安全建议

1. **定期更新系统**: `sudo apt update && sudo apt upgrade`
2. **使用强密码**，定期更换数据库密码和API密钥
3. **配置fail2ban**防止暴力破解
4. **定期备份**数据库和配置文件
5. **监控异常访问**和错误日志
6. **限制SSH访问**，使用密钥认证
7. **配置防火墙**，只开放必要端口
8. **定期审查**用户权限和访问日志

---

## 支持与帮助

如遇到问题：

1. 查看日志文件获取详细错误信息
2. 检查所有服务运行状态
3. 验证环境变量配置正确
4. 确认数据库连接正常
5. 参考常见问题章节

GitHub Issues: https://github.com/Suzuki666888/stock-data-analysis/issues

---

## 更新日志

- **2025-10-28**: 初始版本，支持Ubuntu部署
- 应用已更名为 "Stock Data Analysis"
- 所有用户默认Pro版本（测试阶段）
- 移除学习管理系统模块

---

祝您部署顺利！🚀
