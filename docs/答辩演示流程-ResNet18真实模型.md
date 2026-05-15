# 答辩演示流程：ResNet18 真实模型版本

## 1. 演示前检查

确认模型权重存在：

```text
D:\graduation-project\medical-image-ai-assistant\model\weights\resnet18_chest_xray.pth
```

确认数据集和训练记录存在：

```text
D:\graduation-data\chest-xray
D:\graduation-project\medical-image-ai-assistant\model\training_result_2026-05-15.md
```

## 2. 启动系统

推荐使用真实模型一键启动脚本：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all_real.ps1
```

访问前端：

```text
http://127.0.0.1:5173
```

登录账号：

```text
doctor / 123456
```

## 3. 演示步骤

1. 登录医生工作台。
2. 点击“编辑”修改患者信息。
3. 上传演示图片，例如：

```text
D:\graduation-project\medical-image-ai-assistant\demo_samples\demo_normal.jpeg
D:\graduation-project\medical-image-ai-assistant\demo_samples\demo_pneumonia.jpeg
```

4. 点击“选择文件并开始分析”。
5. 展示 ResNet18 返回的分类结果、模型名称和置信度。
6. 展示 Grad-CAM 热力图区域。
7. 展示结构化辅助报告。
8. 查看历史记录中保存的分析结果。

## 4. 讲解要点

系统采用 ResNet18 迁移学习完成胸部 X 光二分类，分类结果为“正常”和“疑似肺炎”。模型训练使用 Kaggle 胸部 X 光数据集，当前验证准确率约为 84.62%。系统结果仅供医生辅助参考，不作为最终诊断依据。

## 5. 备用方案

如果现场真实模型环境异常，可以启动模拟演示版本：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all.ps1
```

模拟版本仍能完整展示上传、分析、报告和历史记录流程。
