# 接口说明：医学影像 AI 辅助工具

后端基础地址：

```text
http://127.0.0.1:8000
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
| `result` | AI 分类结果：正常 / 疑似肺炎 |
| `confidence` | 模型置信度 |
| `image_url` | 原始图片访问路径 |
| `heatmap_url` | Grad-CAM 热力图访问路径 |
| `report` | 结构化辅助报告 |
| `model_name` | 模型名称 |
| `analysis_mode` | 分析模式：mock / real |

响应示例：

```json
{
  "success": true,
  "message": "分析完成",
  "data": {
    "record_id": 843418,
    "patient_id": 99,
    "result": "疑似肺炎",
    "confidence": 0.97,
    "image_url": "/uploads/843418.jpeg",
    "heatmap_url": "/outputs/843418_gradcam.jpeg",
    "report": "AI 辅助分析结果：疑似肺炎。",
    "model_name": "ResNet18 真实模型",
    "analysis_mode": "real"
  }
}
```

错误示例：

```json
{
  "detail": "请上传图片文件"
}
```

## 3. 历史记录查询

```text
GET /api/records
```

查询参数：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `patient_name` | string | 否 | 按患者姓名模糊查询 |

响应示例：

```json
{
  "success": true,
  "message": "查询成功",
  "data": [
    {
      "record_id": 843418,
      "patient_id": 99,
      "patient_no": "P20260515001",
      "patient_name": "演示患者",
      "gender": "女",
      "age": 42,
      "result": "疑似肺炎",
      "confidence": 0.97,
      "image_url": "/uploads/843418.jpeg",
      "heatmap_url": "/outputs/843418_gradcam.jpeg",
      "report": "AI 辅助分析结果：疑似肺炎。",
      "created_at": "2026-05-15 15:30:00"
    }
  ]
}
```

## 4. 静态资源

原始上传图片：

```text
GET /uploads/{filename}
```

热力图输出：

```text
GET /outputs/{filename}
```
