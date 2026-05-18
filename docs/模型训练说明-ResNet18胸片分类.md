# 模型训练说明：ResNet18 胸片分类

## 1. 模型选择

本系统采用 ResNet18 作为胸部 X 光二分类模型。ResNet18 结构相对轻量，训练速度较快，部署成本较低，适合本科毕业设计和本地演示场景。

模型任务为：

```text
胸部 X 光图片 -> 正常 / 疑似肺炎
```

## 2. 数据集

数据集来源：

```text
Kaggle: paultimothymooney/chest-xray-pneumonia
```

整理后路径：

```text
D:\graduation-data\chest-xray
```

整理后数量：

| 类别 | 训练集 | 验证集 |
|---|---:|---:|
| normal | 1349 | 234 |
| pneumonia | 3883 | 390 |

## 3. 数据预处理

训练前对图片进行统一预处理：

1. 调整尺寸为 `224 x 224`。
2. 转换为 PyTorch 张量。
3. 使用 ImageNet 均值和方差进行归一化。
4. 训练阶段可使用基础数据增强，提高模型泛化能力。

## 4. 训练方法

训练采用迁移学习方法：

1. 加载 torchvision 提供的 ResNet18 预训练模型。
2. 替换最后的全连接层，将输出类别数改为 2。
3. 使用交叉熵损失函数。
4. 针对类别数量不均衡问题加入类别权重。
5. 保存验证集准确率最高的模型权重。

训练命令：

```powershell
python model\train.py --data-dir D:\graduation-data\chest-xray --epochs 3 --batch-size 32
```

## 5. 当前训练结果

当前训练环境：

```text
NVIDIA GeForce RTX 5060 Ti
PyTorch 2.11.0+cu128
```

训练结果：

```text
epoch=1 train_loss=0.1047 val_accuracy=0.8141
epoch=2 train_loss=0.0262 val_accuracy=0.7949
epoch=3 train_loss=0.0150 val_accuracy=0.8462
best_val_accuracy=0.8462
```

当前模型验证准确率约为 `84.62%`。

模型权重路径：

```text
D:\graduation-project\medical-image-ai-assistant\model\weights\resnet18_chest_xray.pth
```

## 6. 模型输出

模型输出包括：

1. 分类结果：正常 / 疑似肺炎。
2. 置信度。
3. Grad-CAM 热力图。

单张图片预测示例：

```json
{
  "label": "疑似肺炎",
  "confidence": 0.9999
}
```

## 7. 说明

模型结果仅作为辅助参考，不作为最终诊断依据。当前模型基于公开数据集训练，实际医学场景中仍需结合临床症状、医生经验和其他检查结果综合判断。
