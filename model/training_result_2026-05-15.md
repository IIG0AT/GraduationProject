# ResNet18 训练结果记录

日期：2026-05-15

## 数据集

数据集来源：Kaggle `paultimothymooney/chest-xray-pneumonia`

下载方式：

```python
import kagglehub
path = kagglehub.dataset_download("paultimothymooney/chest-xray-pneumonia")
```

本机缓存路径：

```text
C:\Users\31621\.cache\kagglehub\datasets\paultimothymooney\chest-xray-pneumonia\versions\2
```

项目训练数据路径：

```text
D:\graduation-data\chest-xray
```

整理策略：

1. 原始 `train + val` 合并为训练集。
2. 原始 `test` 作为验证集。
3. 类别目录统一为 `normal` 和 `pneumonia`。

整理后数量：

| 类别 | 训练集 | 验证集 |
|---|---:|---:|
| normal | 1349 | 234 |
| pneumonia | 3883 | 390 |

## 训练命令

```powershell
python model\train.py --data-dir D:\graduation-data\chest-xray --epochs 1 --batch-size 16
```

## 训练结果

### 第一次训练：CPU，1 epoch

```text
epoch=1 train_loss=0.1046 val_accuracy=0.8558
```

当前验证准确率：`85.58%`

### 第二次训练：CPU，3 epoch

```text
epoch=1 train_loss=0.0966 val_accuracy=0.8718
epoch=2 train_loss=0.0353 val_accuracy=0.8558
epoch=3 train_loss=0.0212 val_accuracy=0.8237
```

结论：第 1 轮效果最好，后续出现过拟合迹象。

### 第三次训练：GPU，3 epoch，类别加权损失

```text
device=cuda
class_to_idx={'normal': 0, 'pneumonia': 1}
epoch=1 train_loss=0.1047 val_accuracy=0.8141
epoch=2 train_loss=0.0262 val_accuracy=0.7949
epoch=3 train_loss=0.0150 val_accuracy=0.8462
最佳验证准确率：0.8462
```

当前保存权重来自第三次训练，验证准确率：`84.62%`。

权重文件：

```text
D:\graduation-project\medical-image-ai-assistant\model\weights\resnet18_chest_xray.pth
```

## 单图预测验证

验证集单图预测结果：

```json
{"label": "疑似肺炎", "confidence": 0.9965}
```

GPU 训练后，normal 样本预测结果：

```json
{"label": "正常", "confidence": 0.9922}
```

pneumonia 样本预测结果：

```json
{"label": "疑似肺炎", "confidence": 0.9999}
```

## 后端真实模式验证

通过 FastAPI 测试客户端调用：

```text
POST /api/images/analyze
```

返回：

```text
status_code=200
success=True
result=疑似肺炎
confidence=0.9965
heatmap_url=/outputs/843418_gradcam.jpeg
```

结论：ResNet18 权重、单图预测、Grad-CAM 生成和后端真实模式接口已经联通。
