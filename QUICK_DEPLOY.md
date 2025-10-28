# 🚀 快速部署指南

## 一键部署脚本（推荐）

```bash
# 1. 上传代码到服务器
scp -r ./stock-data-analysis your-server-ip:~/

# 2. SSH登录服务器
ssh your-server-ip

# 3. 运行部署脚本
cd ~/stock-data-analysis
sudo bash deploy.sh
```

部署脚本会自动完成：
- ✅ 安装所有依赖（Python, PostgreSQL, Nginx）
- ✅ 创建Python虚拟环境
- ✅ 配置数据库
- ✅ 创建systemd服务
- ✅ 初始化数据库表

---

## 手动部署（分步骤）

### 准备工作

```bash
# 1. 更新系统
sudo apt update && sudo apt upgrade -y

# 2. 安装基础软件
sudo apt install -y python3 python3-pip python3-venv git
sudo apt install -y postgresql postgresql-contrib nginx

# 3. 克隆代码
git clone https://github.com/Suzuki666888/stock-data-analysis.git
cd stock-data-analysis
```

### 配置数据库

```bash
# 创建数据库
sudo -u postgres psql
```

在PostgreSQL中执行：
```sql
CREATE DATABASE stockdata;
CREATE USER stockapp WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE stockdata TO stockapp;
\q
```

### 安装Python依赖

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖包
pip install streamlit yfinance plotly pandas numpy
pip install psycopg2-binary werkzeug flask stripe python-dotenv
```

### 配置环境变量

```bash
# 复制示例文件
cp .env.example .env

# 编辑配置（填写真实值）
nano .env
```

必须配置：
- `DATABASE_URL` - 数据库连接
- `DEEPSEEK_API_KEY` - AI功能必需
- `SESSION_SECRET` - 会话加密（32字符以上）

### 初始化数据库

```bash
source venv/bin/activate
export DATABASE_URL="postgresql://stockapp:your-password@localhost/stockdata"
python init_database.py
```

### 创建服务

创建 `/etc/systemd/system/stockanalysis.service`：

```ini
[Unit]
Description=Stock Data Analysis App
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/home/your-username/stock-data-analysis
Environment="PATH=/home/your-username/stock-data-analysis/venv/bin"
EnvironmentFile=/home/your-username/stock-data-analysis/.env
ExecStart=/home/your-username/stock-data-analysis/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable stockanalysis.service
sudo systemctl start stockanalysis.service
```

### 配置Nginx

创建 `/etc/nginx/sites-available/stockanalysis`：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $http_host;
        proxy_buffering off;
    }
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/stockanalysis /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 配置HTTPS（推荐）

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## 验证部署

```bash
# 检查服务状态
sudo systemctl status stockanalysis.service

# 查看日志
sudo journalctl -u stockanalysis.service -f

# 测试访问
curl http://localhost:8501

# 浏览器访问
# http://your-domain.com
```

---

## 常用命令

```bash
# 重启服务
sudo systemctl restart stockanalysis.service

# 停止服务
sudo systemctl stop stockanalysis.service

# 查看实时日志
sudo journalctl -u stockanalysis.service -f

# 更新代码
cd ~/stock-data-analysis
git pull
sudo systemctl restart stockanalysis.service

# 备份数据库
pg_dump -U stockapp stockdata > backup.sql
```

---

## Stripe Webhook配置（如需支付）

1. 创建webhook服务（参考主文档）
2. 在Stripe Dashboard配置webhook端点：
   - URL: `https://your-domain.com/webhook/stripe`
   - 选择事件：`checkout.session.completed`, `customer.subscription.*`
3. 复制Webhook Secret到 `.env` 文件

---

## 故障排除

### 502错误
```bash
# 检查服务是否运行
sudo systemctl status stockanalysis.service
# 检查端口
sudo netstat -tulpn | grep 8501
```

### 数据库连接失败
```bash
# 测试数据库连接
psql -U stockapp -d stockdata -h localhost
# 检查环境变量
cat .env | grep DATABASE_URL
```

### 日志查看
```bash
# systemd日志
sudo journalctl -u stockanalysis.service -n 100

# Nginx日志
sudo tail -f /var/log/nginx/error.log

# 应用日志（如果配置了）
tail -f ~/stock-data-analysis/logs/streamlit.log
```

---

## 完整文档

📖 详细步骤和高级配置请参考：[DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)

---

## 需要帮助？

GitHub Issues: https://github.com/Suzuki666888/stock-data-analysis/issues

---

**祝您部署顺利！** 🎉
