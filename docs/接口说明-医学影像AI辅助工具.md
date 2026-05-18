# 接口说明：医学影像 AI 辅助工具

后端基础地址：

```text
http://127.0.0.1:8000
```

接口统一返回结构：

```json
{
  "success": true,
  "message": "操作说明",
  "data": {}
}
```

## 1. 健康检查

```text
GET /api/health
```

用途：确认后端服务是否正常运行。

响应示例：

```json
{
  "success": true,
  "message": "医学影像 AI 辅助分析后端服务运行中",
  "data": {
    "service": "medical-image-ai-assistant-backend"
  }
}
```

## 2. 图片分析

```text
POST /api/images/analyze
```

请求类型：

```text
multipart/form-data
```

请求字段：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `file` | file | 是 | 胸部 X 光图片 |
| `patient_id` | int | 是 | 患者 ID |
| `patient_no` | string | 否 | 检查号 |
| `patient_name` | string | 否 | 患者姓名 |
| `gender` | string | 否 | 性别 |
| `age` | int | 否 | 年龄 |
| `clinical_info` | string | 否 | 临床信息 |

响应字段：

| 字段 | 说明 |
|---|---|
| `record_id` | 分析记录编号 |
| `patient_id` | 患者 ID |
| `patient_no` | 检查号 |
| `patient_name` | 患者姓名 |
| `result` | AI 分类结果，取值为“正常”或“疑似肺炎” |
| `confidence` | 模型置信度 |
| `image_url` | 原始图片访问路径 |
| `heatmap_url` | Grad-CAM 热力图访问路径 |
| `report` | 结构化辅助报告 |
| `model_name` | 模型名称 |
| `analysis_mode` | 分析模式，取值为 `mock` 或 `real` |

响应示例：

```json
{
  "success": true,
  "message": "分析完成",
  "data": {
    "record_id": 843418,
    "patient_id": 99,
    "patient_no": "P20260515001",
    "patient_name": "演示患者",
    "result": "疑似肺炎",
    "confidence": 0.97,
    "image_url": "/uploads/843418.jpeg",
    "heatmap_url": "/outputs/843418_gradcam.jpeg",
    "report": "AI 辅助分析结果：疑似肺炎。本结果仅供医生辅助参考。",
    "model_name": "ResNet18 真实模型",
    "analysis_mode": "real"
  }
}
```

## 3. 历史记录查询

```text
GET /api/records
```

可选查询参数：

| 参数 | 说明 |
|---|---|
| `patient_name` | 按患者姓名进行模糊查询 |

响应示例：

```json
{
  "success": true,
  "message": "查询成功",
  "data": [
    {
      "record_id": 843418,
      "patient_name": "演示患者",
      "result": "疑似肺炎",
      "confidence": 0.97,
      "created_at": "2026-05-15 15:32:27"
    }
  ]
}
```

## 4. 静态资源访问

原始上传图片：

```text
GET /uploads/{filename}
```

Grad-CAM 热力图：

```text
GET /outputs/{filename}
```

说明：`uploads` 和 `outputs` 是运行时目录，清理项目后可以为空。系统启动和上传分析时会自动创建并写入新文件。

## 5. 错误处理

常见错误包括未上传文件、文件类型不支持、模型权重缺失或推理异常。接口会通过 `success=false` 和 `message` 返回错误原因，前端据此显示提示信息。
