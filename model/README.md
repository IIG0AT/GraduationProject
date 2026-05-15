# ResNet18 模型训练说明

本目录用于训练本科毕设版本的胸部 X 光二分类模型，模型采用 ResNet18，分类结果为“正常”和“疑似肺炎”。

## 数据集目录

请把数据集整理成以下结构：

```text
D:\graduation-data\chest-xray
├─ train
│  ├─ normal
│  └─ pneumonia
└─ val
   ├─ normal
   └─ pneumonia
```

如果你拿到的原始数据只有两个分类目录：

```text
D:\graduation-data\raw-chest-xray
├─ normal
└─ pneumonia
```

可以先运行整理脚本，自动拆分训练集和验证集：

```powershell
python model\prepare_dataset.py --source-dir D:\graduation-data\raw-chest-xray --output-dir D:\graduation-data\chest-xray --val-ratio 0.2
```

如果使用 Kaggle 的 `paultimothymooney/chest-xray-pneumonia` 数据集，下载后可直接整理：

```powershell
python model\prepare_kaggle_chest_xray.py --source-root C:\Users\31621\.cache\kagglehub\datasets\paultimothymooney\chest-xray-pneumonia\versions\2\chest_xray --output-root D:\graduation-data\chest-xray
```

该脚本会把原始 `train + val` 合并为训练集，把原始 `test` 作为验证集。

## 训练模型

首次训练前先安装模型依赖：

```powershell
python -m pip install -r model\requirements.txt
```

```powershell
python model\train.py --data-dir D:\graduation-data\chest-xray --epochs 5 --batch-size 16
```

训练完成后，权重默认保存到：

```text
model\weights\resnet18_chest_xray.pth
```

## 单张图片预测

```powershell
python model\predict.py --image D:\graduation-data\demo\case01.png
```

输出示例：

```json
{"label":"疑似肺炎","confidence":0.8732}
```

## 生成热力图

```powershell
python model\gradcam.py --image D:\graduation-data\demo\case01.png --output backend\outputs\case01_gradcam.png
```

模型结果仅供医生辅助参考，不作为最终诊断依据。

## 当前训练记录

当前已完成一次 ResNet18 训练验证：

```text
epoch=1 train_loss=0.1046 val_accuracy=0.8558
```

详细记录见：

```text
model\training_result_2026-05-15.md
```
