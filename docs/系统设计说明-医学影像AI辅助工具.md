# 系统设计说明：医学影像 AI 辅助工具

## 1. 系统目标

本系统面向基层医疗场景，提供胸部 X 光医学影像的 AI 辅助分析能力。系统支持医生登录、患者信息维护、胸片上传、ResNet18 模型辅助分类、置信度展示、Grad-CAM 热力图展示、结构化辅助报告生成和历史记录查询。

系统定位为医生辅助参考工具，不替代医生诊断。所有分析结果均需结合患者临床表现、体征和其他检查结果综合判断。

## 2. 总体架构

系统采用前后端分离架构：

```text
Vue3 前端工作台
  -> FastAPI 后端接口
  -> AI 分析服务
  -> ResNet18 模型推理 / 模拟分析
  -> JSON 历史记录存储
```

前端负责交互展示，后端负责文件上传、模型调用、结果封装和历史记录保存。AI 分析服务支持 `mock` 和 `real` 两种模式，便于答辩演示和真实模型推理切换。

## 3. 前端模块

前端采用 Vue3、Element Plus 和 Vite 实现，主要模块包括：

| 模块 | 功能 |
|---|---|
| 登录页 | 医生演示账号登录 |
| 患者信息卡 | 展示并编辑患者姓名、性别、年龄、检查号、临床信息 |
| 影像上传 | 上传胸部 X 光图片 |
| 影像预览 | 展示原始胸片和热力图叠加效果 |
| AI 分析结果 | 展示模型名称、分析模式、分类结果和置信度 |
| 辅助报告 | 展示结构化报告和医学免责声明 |
| 历史记录 | 查询并回看历史分析记录 |

## 4. 后端模块

后端采用 FastAPI 实现，主要模块包括：

| 模块 | 文件 | 功能 |
|---|---|---|
| 应用入口 | `backend/app/main.py` | 注册路由、静态资源和跨域配置 |
| 图片分析接口 | `backend/app/api/images.py` | 接收图片和患者信息，调用 AI 服务 |
| 历史记录接口 | `backend/app/api/records.py` | 查询历史分析记录 |
| 模拟 AI 服务 | `backend/app/services/mock_ai_service.py` | 演示模式下生成稳定模拟结果 |
| 真实 AI 服务 | `backend/app/services/real_ai_service.py` | 调用 ResNet18 权重完成真实推理 |
| 记录服务 | `backend/app/services/record_service.py` | 保存和查询 JSON / MySQL 记录 |

## 5. AI 模型模块

AI 模型采用 ResNet18 迁移学习实现胸部 X 光二分类，分类结果为：

1. 正常。
2. 疑似肺炎。

模型相关脚本位于 `model` 目录：

| 文件 | 功能 |
|---|---|
| `prepare_dataset.py` | 整理 Kaggle 胸片数据集 |
| `train.py` | 训练 ResNet18 二分类模型 |
| `predict.py` | 对单张图片进行预测 |
| `gradcam.py` | 生成 Grad-CAM 热力图 |

模型权重位于：

```text
model\weights\resnet18_chest_xray.pth
```

## 6. 数据流程

```text
医生登录
  -> 编辑患者信息
  -> 上传胸部 X 光图片
  -> 后端保存原图
  -> 调用 ResNet18 模型推理
  -> 生成分类结果和置信度
  -> 生成 Grad-CAM 热力图
  -> 生成结构化辅助报告
  -> 保存历史记录
  -> 前端展示完整结果
```

## 7. 存储设计

当前默认使用 JSON 文件保存历史记录，适合本地演示和答辩环境。系统也预留了 MySQL 脚本和 SQLAlchemy 模型，后续可切换到 MySQL 存储。

运行时路径：

```text
backend\data\records.json
backend\uploads
backend\outputs
```

说明：这些目录属于运行时数据。项目清理后可以为空，系统启动或执行一次图片分析后会重新生成。

## 8. 部署方式

模拟演示模式：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all.ps1
```

真实模型模式：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all_real.ps1
```

首次启动如果前端依赖不存在，启动脚本会自动执行 `npm install`。真实模型模式需要保证模型权重文件存在。

## 9. 设计说明

本项目以毕业设计演示和本地可部署为主要目标，因此优先保证流程完整、启动方便、界面可演示和模型结果可解释。系统不是临床级诊断系统，后续如需实际应用，还需要进行更大规模数据训练、临床验证、权限控制、日志审计和安全合规改造。
