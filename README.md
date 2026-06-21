# 基于小波变换的真实 12 导联心电信号去噪与特征保留研究

本项目是《信号与系统》课程报告配套代码。实验使用真实公开数据：

- ECG：PTB-XL v1.0.3，真实临床 12 导联心电记录。
- 噪声：MIT-BIH Noise Stress Test Database v1.0.0，真实动态噪声，包括 `bw`、`ma`、`em`。

代码不会生成高斯噪声或正弦噪声。噪声只进行重采样和幅值缩放，以匹配 ECG 长度与目标 SNR。

## 运行方式

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python python/run_pipeline.py
```

运行后会生成：

- `data/processed/`：10 条 PTB-XL 记录、3 类 NSTDB 噪声、指标 CSV。
- `figures/`：报告使用的实验图。
- `report/`：课程报告 DOCX。

如需分步运行：

```bash
python python/download_data.py
python python/wavelet_denoise.py
python python/plot_results.py
python python/generate_report.py
python python/project_status.py
```

MATLAB 复现：

```matlab
run('matlab/ecg_wavelet_denoise.m')
```

MATLAB 脚本读取 Python 导出的 CSV，因此不需要在 MATLAB 中重新下载 PhysioNet 数据。

## 数据说明

PTB-XL 全量数据约 3GB，本项目只读取 10 条低采样版 12 导联记录，便于老师下载和复现。NSTDB 噪声片段来自真实动态采集记录：

- `bw`: baseline wander
- `ma`: muscle artifact
- `em`: electrode motion artifact

## 引用

Goldberger A, Amaral L, Glass L, Hausdorff J, Ivanov PC, Mark R, Mietus JE, Moody GB, Peng CK, Stanley HE. PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. Circulation. 2000.

Wagner P, Strodthoff N, Bousseljot R, Samek W, Schaeffter T. PTB-XL, a large publicly available electrocardiography dataset. PhysioNet. 2022. https://doi.org/10.13026/kfzx-aw45

Moody GB, Muldrow WE, Mark RG. A noise stress test for arrhythmia detectors. Computers in Cardiology. 1984; 11:381-384.
