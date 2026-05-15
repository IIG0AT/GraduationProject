# 本地部署说明

## 后端启动

```powershell
cd D:\graduation-project\medical-image-ai-assistant\backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

默认使用本地 JSON 保存历史记录，适合演示和联调。

也可以直接运行：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_backend.ps1
```

## 切换到 MySQL

当前电脑如果还没有安装 MySQL，可以先继续使用默认 JSON 模式完成演示。安装 MySQL 后再执行下面步骤。

1. 在 MySQL 中执行：

```powershell
mysql -u root -p < D:\graduation-project\medical-image-ai-assistant\database\schema.sql
mysql -u root -p < D:\graduation-project\medical-image-ai-assistant\database\seed.sql
```

2. 创建或确认数据库用户，例如：

```sql
CREATE USER IF NOT EXISTS 'medical_ai'@'localhost' IDENTIFIED BY 'medical_ai_password';
GRANT ALL PRIVILEGES ON medical_image_ai.* TO 'medical_ai'@'localhost';
FLUSH PRIVILEGES;
```

3. 启动后端前设置环境变量：

```powershell
$env:MEDICAL_AI_RECORD_STORE_BACKEND = "mysql"
$env:MEDICAL_AI_DATABASE_URL = "mysql+pymysql://medical_ai:medical_ai_password@127.0.0.1:3306/medical_image_ai?charset=utf8mb4"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

也可以直接运行 MySQL 模式后端脚本：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_backend_mysql.ps1
```

或者运行初始化脚本：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\init_mysql.ps1
```

## 前端启动

```powershell
cd D:\graduation-project\medical-image-ai-assistant\frontend
npm install
npm run dev
```

访问地址：

```text
http://127.0.0.1:5173
```

## 一键启动演示版

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all.ps1
```

该脚本会分别打开后端和前端窗口。默认使用 JSON 历史记录存储，不依赖 MySQL。

## 启用 ResNet18 真实模型模式

真实模型模式需要先安装模型依赖并训练权重：

```powershell
python -m pip install -r D:\graduation-project\medical-image-ai-assistant\model\requirements.txt
python D:\graduation-project\medical-image-ai-assistant\model\train.py --data-dir D:\graduation-data\chest-xray --epochs 5 --batch-size 16
```

训练完成后，权重默认位于：

```text
D:\graduation-project\medical-image-ai-assistant\model\weights\resnet18_chest_xray.pth
```

然后可以使用真实模型模式启动后端：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_backend_real.ps1
```

答辩演示时，也可以一键启动真实模型后端和前端：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all_real.ps1
```

也可以手动设置环境变量：

```powershell
$env:MEDICAL_AI_AI_MODE = "real"
$env:MEDICAL_AI_MODEL_WEIGHTS_PATH = "D:\graduation-project\medical-image-ai-assistant\model\weights\resnet18_chest_xray.pth"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

如果还没有训练权重，建议继续使用默认模拟演示模式：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_backend.ps1
```
