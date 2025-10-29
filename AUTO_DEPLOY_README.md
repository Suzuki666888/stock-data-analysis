# 🚀 自动化部署说明

## 部署方式选择

我为您准备了两种自动化部署方式，根据您的情况选择：

---

## 方式一：一键远程部署（推荐）⭐

**适用场景**: 在本地电脑上一键完成上传和部署

### 使用步骤

1. **在本地项目目录运行**:
```bash
bash upload-and-deploy.sh
```

2. **脚本会自动完成**:
   - ✅ 压缩项目文件
   - ✅ 上传到服务器 (47.236.254.62)
   - ✅ 解压文件
   - ✅ 安装所有依赖
   - ✅ 配置数据库
   - ✅ 配置Nginx
   - ✅ 申请SSL证书

3. **等待5-10分钟**，部署完成后访问:
   - http://finai.icu
   - https://finai.icu (配置SSL后)

---

## 方式二：服务器端部署

**适用场景**: 代码已在服务器上，或手动上传

### 步骤1: 上传代码到服务器

```bash
# 方法A: 使用scp上传
scp -r ./stock-data-analysis root@47.236.254.62:/root/

# 方法B: 使用git克隆
ssh root@47.236.254.62
git clone https://github.com/Suzuki666888/stock-data-analysis.git
```

### 步骤2: SSH登录服务器

```bash
ssh root@47.236.254.62
```

### 步骤3: 运行部署脚本

```bash
cd /root/stock-data-analysis
sudo bash auto-deploy.sh
```

按提示操作，脚本会自动完成所有配置。

---

## 部署后配置

### 1. 配置API密钥（必需）

SSH登录服务器：
```bash
ssh root@47.236.254.62
```

编辑环境变量：
```bash
sudo nano /var/www/stock-analysis/.env
```

填写以下必需的API密钥：
```bash
# DeepSeek API Key (必需 - AI功能)
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxx

# Alpha Vantage API Key (可选)
ALPHA_VANTAGE_API_KEY=your-key-here

# Stripe Keys (如需支付功能)
STRIPE_SECRET_KEY=sk_live_xxxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxx
```

保存后 (Ctrl+O, Enter, Ctrl+X)

### 2. 重启服务

```bash
sudo systemctl restart stockanalysis.service
sudo systemctl restart stockanalysis-webhook.service
```

### 3. 验证部署

```bash
# 检查服务状态
sudo systemctl status stockanalysis.service

# 查看日志
sudo journalctl -u stockanalysis.service -f
```

---

## 访问应用

### HTTP访问
- http://finai.icu
- http://47.236.254.62

### HTTPS访问（SSL配置后）
- https://finai.icu

---

## 常用管理命令

### 服务管理
```bash
# 重启应用
sudo systemctl restart stockanalysis.service

# 停止应用
sudo systemctl stop stockanalysis.service

# 启动应用
sudo systemctl start stockanalysis.service

# 查看状态
sudo systemctl status stockanalysis.service
```

### 日志查看
```bash
# 实时查看应用日志
sudo journalctl -u stockanalysis.service -f

# 查看最近100行日志
sudo journalctl -u stockanalysis.service -n 100

# 查看Nginx日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### 更新应用
```bash
# 拉取最新代码
cd /var/www/stock-analysis
sudo -u stockapp git pull

# 重启服务
sudo systemctl restart stockanalysis.service
```

### 数据库管理
```bash
# 连接数据库
sudo -u stockapp psql -d stockdata

# 备份数据库
sudo -u postgres pg_dump stockdata > backup_$(date +%Y%m%d).sql

# 恢复数据库
sudo -u postgres psql stockdata < backup_20250101.sql
```

---

## 配置SSL证书（HTTPS）

如果部署时跳过了SSL配置，可以手动配置：

```bash
# 安装certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书（确保域名已解析）
sudo certbot --nginx -d finai.icu -d www.finai.icu

# 测试自动续期
sudo certbot renew --dry-run
```

证书会自动每90天续期。

---

## Stripe Webhook配置

如果需要支付功能：

### 1. 在Stripe Dashboard配置

1. 登录 https://dashboard.stripe.com/
2. 导航到 **Developers** > **Webhooks**
3. 点击 **Add endpoint**
4. 输入: `https://finai.icu/webhook/stripe`
5. 选择事件:
   - `checkout.session.completed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
6. 复制 **Signing secret**

### 2. 更新环境变量

```bash
sudo nano /var/www/stock-analysis/.env
```

添加webhook secret并重启服务。

---

## 故障排除

### 1. 无法访问网站

**检查服务**:
```bash
sudo systemctl status stockanalysis.service
sudo systemctl status nginx
```

**检查端口**:
```bash
sudo netstat -tulpn | grep -E '8501|80|443'
```

**检查防火墙**:
```bash
sudo ufw status
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```

### 2. 502 Bad Gateway

**原因**: Streamlit服务未运行

**解决**:
```bash
sudo systemctl restart stockanalysis.service
sudo journalctl -u stockanalysis.service -n 50
```

### 3. 数据库连接错误

**检查数据库**:
```bash
sudo systemctl status postgresql
sudo -u postgres psql -l
```

**查看凭据**:
```bash
cat /var/www/stock-analysis/.db_credentials
```

### 4. SSL证书问题

**检查证书状态**:
```bash
sudo certbot certificates
```

**手动续期**:
```bash
sudo certbot renew
```

---

## 域名DNS配置

确保域名 `finai.icu` 的DNS记录已正确配置：

### A记录
```
类型: A
名称: @
值: 47.236.254.62
TTL: 600
```

### WWW记录
```
类型: A
名称: www
值: 47.236.254.62
TTL: 600
```

DNS解析通常需要几分钟到几小时生效。

---

## 性能优化建议

1. **启用数据库连接池**
2. **配置Redis缓存** (可选)
3. **使用CDN加速静态资源**
4. **定期清理日志文件**
5. **监控资源使用情况**

---

## 安全建议

1. ✅ 定期更新系统: `sudo apt update && sudo apt upgrade`
2. ✅ 更换数据库密码并妥善保管
3. ✅ 配置fail2ban防止暴力破解
4. ✅ 定期备份数据库
5. ✅ 监控异常访问日志
6. ✅ 使用SSH密钥认证代替密码

---

## 目录结构

```
/var/www/stock-analysis/     # 应用目录
├── app.py                   # 主应用
├── utils/                   # 工具模块
├── venv/                    # Python虚拟环境
├── logs/                    # 日志文件
├── .env                     # 环境变量
└── .db_credentials          # 数据库凭据

/etc/systemd/system/
├── stockanalysis.service           # 主应用服务
└── stockanalysis-webhook.service   # Webhook服务

/etc/nginx/sites-available/
└── stockanalysis            # Nginx配置
```

---

## 获取帮助

- **GitHub Issues**: https://github.com/Suzuki666888/stock-data-analysis/issues
- **详细文档**: /var/www/stock-analysis/DEPLOYMENT_GUIDE.md

---

## 快速参考

| 操作 | 命令 |
|------|------|
| 查看应用状态 | `sudo systemctl status stockanalysis.service` |
| 重启应用 | `sudo systemctl restart stockanalysis.service` |
| 查看日志 | `sudo journalctl -u stockanalysis.service -f` |
| 编辑配置 | `sudo nano /var/www/stock-analysis/.env` |
| 访问数据库 | `sudo -u stockapp psql -d stockdata` |
| 重启Nginx | `sudo systemctl restart nginx` |
| 更新SSL证书 | `sudo certbot renew` |

---

**祝您部署顺利！** 🎉

如有任何问题，请查看详细日志或联系技术支持。
