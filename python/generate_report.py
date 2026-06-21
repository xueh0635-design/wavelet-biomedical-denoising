"""Build the Word course report from real experiment outputs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from project_config import FIGURES_DIR, PROCESSED_DIR, REPORT_DIR, TARGET_SNR_DB, THRESHOLD_SCALE, WAVELET, WAVELET_LEVEL


TITLE = "基于小波变换的真实12导联心电信号去噪与特征保留研究"
OUT_DOCX = REPORT_DIR / "基于小波变换的真实12导联心电信号去噪与特征保留研究.docx"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(9)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_paragraph(doc: Document, text: str, first_line: bool = True) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    if first_line:
        p.paragraph_format.first_line_indent = Pt(21)
    run = p.add_run(text)
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(11)


def add_heading(doc: Document, text: str, level: int) -> None:
    p = doc.add_heading(text, level=level)
    run = p.runs[0]
    run.font.name = "黑体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_figure(doc: Document, filename: str, caption: str, width_cm: float = 15.2) -> None:
    path = FIGURES_DIR / filename
    if not path.exists():
        return
    doc.add_picture(str(path), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    run = cap.runs[0]
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(9)


def add_code_block(doc: Document, code: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(code)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)


def build_metrics_table(doc: Document, metrics: pd.DataFrame) -> None:
    summary = metrics.groupby("lead", sort=False)[
        ["input_snr_db", "output_snr_db", "snr_improvement_db", "rmse_noisy", "rmse_denoised", "corr_noisy", "corr_denoised"]
    ].mean()
    table = doc.add_table(rows=1, cols=8)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    headers = ["导联", "输入SNR", "输出SNR", "提升", "含噪RMSE", "去噪RMSE", "含噪相关", "去噪相关"]
    for cell, header in zip(table.rows[0].cells, headers):
        set_cell_text(cell, header, bold=True)
        set_cell_shading(cell, "D9EAF7")

    for lead, row in summary.iterrows():
        cells = table.add_row().cells
        values = [
            lead,
            f"{row['input_snr_db']:.2f}",
            f"{row['output_snr_db']:.2f}",
            f"{row['snr_improvement_db']:.2f}",
            f"{row['rmse_noisy']:.4f}",
            f"{row['rmse_denoised']:.4f}",
            f"{row['corr_noisy']:.3f}",
            f"{row['corr_denoised']:.3f}",
        ]
        for cell, value in zip(cells, values):
            set_cell_text(cell, value)

    note = doc.add_paragraph("表1  10条真实PTB-XL记录在12导联上的平均去噪指标")
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.runs[0].font.size = Pt(9)


def configure_styles(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.7)
    section.right_margin = Cm(2.7)
    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11)


def build_report() -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PROCESSED_DIR / "manifest.json").read_text(encoding="utf-8"))
    metrics = pd.read_csv(PROCESSED_DIR / "metrics.csv")
    overall = metrics[
        ["input_snr_db", "output_snr_db", "snr_improvement_db", "rmse_noisy", "rmse_denoised", "corr_noisy", "corr_denoised"]
    ].mean()

    doc = Document()
    configure_styles(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(26)
    run = title.add_run("信号与系统课程报告")
    run.bold = True
    run.font.name = "黑体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    run.font.size = Pt(22)

    info = [
        f"题目：{TITLE}",
        "姓名：________________",
        "学号：________________",
        "班级：________________",
        "指导老师：李畅",
        "日期：2026年6月",
    ]
    for item in info:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(12)
        r = p.add_run(item)
        r.font.name = "宋体"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        r.font.size = Pt(14)
    doc.add_page_break()

    add_heading(doc, "目录", 1)
    toc_items = [
        "摘要",
        "一、心电信号与生物医学信号处理背景",
        "二、傅里叶变换的局限与小波变换理论基础",
        "三、真实ECG数据集与真实噪声数据集",
        "四、小波阈值去噪算法设计",
        "五、10条12导联ECG实验与结果分析",
        "六、创新点、局限性与总结",
        "参考文献",
    ]
    for item in toc_items:
        add_paragraph(doc, item, first_line=False)
    doc.add_page_break()

    add_heading(doc, "摘要", 1)
    add_paragraph(
        doc,
        "心电信号是临床诊断中应用最广泛的生物医学信号之一，但其采集过程容易受到基线漂移、肌电干扰和电极运动伪迹等噪声影响。"
        "传统傅里叶变换能够描述信号的整体频率结构，却难以同时体现心电信号在时间位置和频率成分上的局部变化。"
        "本文以小波变换为核心工具，选取PTB-XL数据库中的10条真实12导联心电记录，并叠加MIT-BIH Noise Stress Test Database中的三类真实动态噪声，"
        "构建一个可复现的心电去噪实验。实验采用db6小波进行多尺度分解，对细节系数进行保守软阈值处理，以在降低噪声的同时尽量保留QRS波群等关键形态特征。"
        f"结果显示，在目标输入SNR约为{TARGET_SNR_DB:.0f} dB的真实噪声压力测试下，12导联平均SNR由{overall['input_snr_db']:.2f} dB提升至{overall['output_snr_db']:.2f} dB，"
        f"平均RMSE由{overall['rmse_noisy']:.4f}降至{overall['rmse_denoised']:.4f}。"
        "研究表明，小波变换适合处理心电这类非平稳信号，能够作为信号与系统课程中频域分析、系统响应与数字滤波知识的综合应用案例。",
    )
    add_paragraph(doc, "关键词：小波变换；心电信号；PTB-XL；MIT-BIH噪声库；12导联；信号去噪", first_line=False)

    add_heading(doc, "一、心电信号与生物医学信号处理背景", 1)
    add_paragraph(
        doc,
        "生物医学信号通常来源于人体器官或组织的电活动、机械活动和化学活动，具有幅值微弱、个体差异明显、非线性和非平稳等特点。"
        "心电信号记录心脏除极和复极过程，是判断心律失常、心肌缺血、传导阻滞等疾病的重要依据。标准12导联心电图从不同空间方向观察心脏电活动，"
        "能够提供比单导联更丰富的诊断信息。",
    )
    add_paragraph(
        doc,
        "在真实采集环境中，心电信号很难保持理想状态。患者呼吸和体动会引起基线漂移，肌肉收缩会形成高频肌电干扰，电极接触变化则会产生突发伪迹。"
        "这些噪声不仅影响波形可读性，也会干扰后续R峰检测、心率变异性分析和自动诊断算法。因此，心电去噪并不是简单的图像美化，而是临床信号分析前的重要预处理步骤。",
    )

    add_heading(doc, "二、傅里叶变换的局限与小波变换理论基础", 1)
    add_paragraph(
        doc,
        "信号与系统课程中，傅里叶变换将信号表示为不同频率复指数信号的线性组合，适合分析平稳信号的频谱组成。"
        "然而心电信号的P波、QRS波群和T波在时间轴上具有明确位置，且QRS波群持续时间短、频率成分较宽。"
        "如果只观察整体频谱，就难以判断某一段突发噪声发生在何时，也难以在滤波时兼顾去噪和形态保留。",
    )
    add_paragraph(
        doc,
        "小波变换使用可伸缩、可平移的小波基函数来分析信号。尺度较小时，小波能够刻画快速变化和高频细节；尺度较大时，小波能够描述慢变化趋势。"
        "这种时频局部化能力使小波变换特别适合处理心电、脑电、肌电等非平稳生物医学信号。本文选择db6小波，是因为Daubechies类小波具有紧支撑和较好的波形近似能力，"
        "在心电去噪研究中较常见。",
    )

    add_heading(doc, "三、真实ECG数据集与真实噪声数据集", 1)
    add_paragraph(
        doc,
        "本文使用的心电信号来自PTB-XL v1.0.3。PTB-XL是公开的大规模临床12导联心电数据库，包含21799条10秒心电记录，来源于18869名患者，"
        "并提供诊断标签和标准导联信息。为了便于课程报告复现，本文不下载全量数据库，而是通过脚本读取前10条低采样版记录，每条记录保留完整12导联。",
    )
    add_paragraph(
        doc,
        "噪声信号来自MIT-BIH Noise Stress Test Database。该数据库提供从真实动态心电记录中提取的噪声，包括baseline wander（bw）、muscle artifact（ma）"
        "和electrode motion artifact（em）。本文实验将三类真实噪声按确定性偏移混合后叠加到每个导联上，只进行重采样和幅值缩放，不生成高斯噪声或正弦噪声，"
        "从而保证原始心电和后续噪声都具有真实来源。",
    )
    add_figure(doc, "ten_ptbxl_records_leadII.png", "图1  本文选取的10条真实PTB-XL记录（Lead II展示）")
    add_figure(doc, "ptbxl_12lead_overview.png", "图2  典型PTB-XL记录的真实12导联心电总览")
    add_figure(doc, "real_noise_examples.png", "图3  NSTDB三类真实噪声：bw、ma、em")

    add_heading(doc, "四、小波阈值去噪算法设计", 1)
    add_paragraph(
        doc,
        "实验流程包括真实数据读取、真实噪声叠加、小波分解、细节系数阈值处理、信号重构和指标评估。"
        "为了模拟较强干扰场景，脚本将真实噪声缩放到目标输入SNR约0 dB。缩放只改变噪声幅值，不改变噪声的真实波形来源。"
        f"小波去噪采用{WAVELET}小波，最大分解层数设为{WAVELET_LEVEL}，阈值系数设为{THRESHOLD_SCALE}。"
        "在实现中，较强阈值只作用于较细的细节层，较粗尺度成分保留更多，以避免削弱QRS波群和ST-T段形态。",
    )
    add_code_block(
        doc,
        "coeffs = pywt.wavedec(noisy, 'db6', mode='symmetric', level=level)\n"
        "sigma = median(abs(D1 - median(D1))) / 0.6745\n"
        "for each detail coefficient band:\n"
        "    threshold = band_scale * sigma * sqrt(2 * log(N))\n"
        "    detail = pywt.threshold(detail, threshold, mode='soft')\n"
        "denoised = pywt.waverec(thresholded_coeffs, 'db6')",
    )
    add_figure(doc, "wavelet_decomposition_coefficients.png", "图4  典型Lead II含噪心电的小波分解系数")

    add_heading(doc, "五、10条12导联ECG实验与结果分析", 1)
    add_paragraph(
        doc,
        "实验共处理10条真实PTB-XL记录，每条记录包含12个导联，因此共有120组导联级实验样本。"
        "每组样本均叠加NSTDB的bw、ma和em真实噪声混合信号。评价指标包括输入SNR、输出SNR、SNR提升、RMSE和相关系数。"
        "其中SNR反映信号相对于噪声的能量优势，RMSE反映去噪结果与原始真实心电的平均误差，相关系数用于观察整体形态保持情况。",
    )
    add_figure(doc, "leadII_denoising_comparison.png", "图5  典型Lead II：原始真实心电、叠加真实噪声后、小波去噪后")
    build_metrics_table(doc, metrics)
    add_figure(doc, "snr_by_lead.png", "图6  12导联平均SNR去噪前后对比")
    add_figure(doc, "rmse_by_lead.png", "图7  12导联平均RMSE去噪前后对比")
    add_paragraph(
        doc,
        f"从整体结果看，输入SNR平均约为{overall['input_snr_db']:.2f} dB，去噪后提升到{overall['output_snr_db']:.2f} dB，平均提升{overall['snr_improvement_db']:.2f} dB；"
        f"RMSE由{overall['rmse_noisy']:.4f}下降到{overall['rmse_denoised']:.4f}。"
        f"相关系数由{overall['corr_noisy']:.3f}变化到{overall['corr_denoised']:.3f}，说明在降低误差的同时整体波形相关性基本保持。"
        "由于本文刻意采用真实噪声并设置0 dB压力测试，指标提升幅度不像理想合成噪声实验那样夸张，但更能反映真实场景下算法的实际表现。",
    )

    add_heading(doc, "六、创新点、局限性与总结", 1)
    add_paragraph(
        doc,
        "本文的创新点主要体现在三方面。第一，实验不是使用人工生成的正弦噪声或高斯噪声，而是将PTB-XL真实12导联心电与NSTDB真实动态噪声结合，"
        "使课程报告具有更强的工程真实性。第二，实验对象从单导联扩展到10条记录的12导联，共120组样本，能够观察不同导联在同一算法下的表现差异。"
        "第三，报告配套Python和MATLAB代码，老师可以直接从GitHub下载后复现实验，体现了可验证、可复现的研究习惯。",
    )
    add_paragraph(
        doc,
        "本文也存在局限。小波阈值参数仍然是经验设定，没有针对不同导联自适应优化；实验只选取10条记录，尚不能代表全部临床心电类型；"
        "指标中主要关注SNR和RMSE，尚未进一步验证R峰检测准确率或疾病分类性能。后续可以引入MIT-BIH Arrhythmia Database的标注信息，"
        "比较去噪前后R峰检测、心率估计或分类模型的变化。",
    )
    add_paragraph(
        doc,
        "通过本次报告，我对信号与系统课程中的频域分析、线性变换、滤波和系统响应有了更具体的理解。"
        "傅里叶变换让我认识到信号可以从频率角度解释，而小波变换进一步说明，对于心电这类非平稳信号，仅仅知道整体频率并不够，"
        "还需要关注频率成分出现的时间位置。将理论公式、真实数据和可运行代码结合起来，也让我体会到课程知识在生物医学工程中的实际价值。",
    )

    add_heading(doc, "参考文献", 1)
    refs = [
        "[1] Oppenheim A V, Willsky A S. Signals and Systems. Prentice Hall.",
        "[2] Mallat S. A Wavelet Tour of Signal Processing. Academic Press.",
        "[3] Goldberger A L, Amaral L A N, Glass L, et al. PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals[J]. Circulation, 2000.",
        "[4] Wagner P, Strodthoff N, Bousseljot R, et al. PTB-XL, a large publicly available electrocardiography dataset. PhysioNet, 2022. DOI: 10.13026/kfzx-aw45.",
        "[5] Moody G B, Muldrow W E, Mark R G. A noise stress test for arrhythmia detectors[C]. Computers in Cardiology, 1984: 381-384.",
        "[6] Donoho D L. De-noising by soft-thresholding[J]. IEEE Transactions on Information Theory, 1995, 41(3): 613-627.",
    ]
    for ref in refs:
        add_paragraph(doc, ref, first_line=False)

    doc.save(OUT_DOCX)
    return OUT_DOCX


if __name__ == "__main__":
    print(build_report())
