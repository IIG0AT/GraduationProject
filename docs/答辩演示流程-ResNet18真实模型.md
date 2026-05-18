# 答辩演示流程：ResNet18 真实模型版本

## 1. 演示前检查

确认模型权重存在：

```text
D:\graduation-project\medical-image-ai-assistant\model\weights\resnet18_chest_xray.pth
```

确认演示样本存在：

```text
D:\graduation-project\medical-image-ai-assistant\demo_samples\demo_normal.jpeg
D:\graduation-project\medical-image-ai-assistant\demo_samples\demo_pneumonia.jpeg
```

确认训练数据和训练记录存在：

```text
D:\graduation-data\chest-xray
D:\graduation-project\medical-image-ai-assistant\model\training_result_2026-05-15.md
```

## 2. 启动系统

推荐使用真实模型一键启动脚本：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all_real.ps1
```

如果需要双击启动，可使用项目根目录或 `deploy` 目录中的真实模型启动脚本。首次启动如果前端依赖不存在，脚本会自动执行 `npm install`，耗时会比平时更长。

访问前端：

```text
http://127.0.0.1:5173
```

登录账号：

```text
doctor / 123456
```

## 3. 推荐演示步骤

1. 打开系统并登录医生工作台。
2. 点击“编辑”修改患者信息，例如姓名、性别、年龄、检查号和临床信息。
3. 上传演示胸片，建议先上传 `demo_pneumonia.jpeg`，再上传 `demo_normal.jpeg` 做对比。
4. 点击“选择文件并开始分析”。
5. 展示 ResNet18 返回的分类结果、模型名称、分析模式和置信度。
6. 展示 Grad-CAM 热力图，说明红色区域代表模型关注较高的位置。
7. 展示结构化辅助报告，并强调系统结果仅供医生参考。
8. 查看历史记录，说明系统可以保存本次分析结果。

## 4. 讲解要点

系统采用 Vue3、Element Plus 和 Vite 构建前端工作台，采用 FastAPI 构建后端接口，使用 PyTorch 和 torchvision 加载 ResNet18 模型完成胸部 X 光二分类推理。

模型任务为：

```text
胸部 X 光图像 -> 正常 / 疑似肺炎
```

当前模型基于 Kaggle 胸部 X 光肺炎数据集训练，整理后的验证集准确率约为 `84.62%`。系统同时提供 Grad-CAM 热力图，用于展示模型关注区域，提高结果的可解释性。

答辩时需要强调：本系统是医学影像 AI 辅助分析工具，不能替代医生诊断，分析结果必须结合患者临床症状、体征和其他检查结果综合判断。

## 5. 备用方案

如果真实模型环境异常，可启动模拟演示版本：

```powershell
D:\graduation-project\medical-image-ai-assistant\deploy\start_all.ps1
```

模拟版本仍可完整展示登录、患者信息维护、影像上传、AI 分析、热力图、报告和历史记录流程，适合作为答辩现场兜底方案。
