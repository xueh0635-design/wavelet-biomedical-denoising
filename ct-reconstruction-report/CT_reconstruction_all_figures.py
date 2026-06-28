from pathlib import Path
import json
import warnings
import shutil

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from matplotlib import rcParams, font_manager
from pydicom import dcmread
from pydicom.data import get_testdata_file
from urllib.request import urlretrieve
from skimage.transform import radon, iradon
from skimage.metrics import mean_squared_error, peak_signal_noise_ratio, structural_similarity
from scipy.interpolate import griddata
from scipy.ndimage import map_coordinates
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import ImageFormatter

# =====================
# PyCharm直接运行版说明
# 1. 直接点击运行本文件即可。
# 2. 程序优先读取 data/CT_small.dcm；若不存在，则使用pydicom官方示例数据或自动下载。
# 3. 运行完成后，会在本文件同目录下生成 generated_images 文件夹。
# 4. 输出包括：27幅PNG图片 + 1个results.json结果文件。
# =====================

BASE_DIR = Path(__file__).resolve().parent
OUT = BASE_DIR / 'generated_images'
CLEAN_OUTPUT = True   # 如果已存在 generated_images，则先删除再重建


def configure_chinese_font():
    preferred_paths = [
        Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),
        Path('/usr/share/fonts/opentype/noto/NotoSansCJKsc-Regular.otf'),
        Path('/System/Library/Fonts/PingFang.ttc'),
        Path('C:/Windows/Fonts/msyh.ttc'),
        Path('C:/Windows/Fonts/simhei.ttf'),
    ]
    for path in preferred_paths:
        if path.exists():
            try:
                font_manager.fontManager.addfont(str(path))
                name = font_manager.FontProperties(fname=str(path)).get_name()
                rcParams['font.family'] = name
                rcParams['font.sans-serif'] = [name]
                return name
            except Exception:
                pass

    preferred_names = [
        'Noto Sans CJK SC', 'Microsoft YaHei', 'SimHei',
        'PingFang SC', 'Arial Unicode MS', 'DejaVu Sans',
    ]
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in preferred_names:
        if name in available:
            rcParams['font.family'] = name
            rcParams['font.sans-serif'] = [name]
            return name

    warnings.warn('未找到中文字体，图中的中文可能显示为方框；算法结果不受影响。')
    return 'DejaVu Sans'


def prepare_output_dir():
    if CLEAN_OUTPUT and OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)


def get_dicom_path():
    # 优先读取随代码包提供的真实DICOM文件。
    candidates = [
        BASE_DIR / 'data' / 'CT_small.dcm',
        BASE_DIR / 'CT_small.dcm',
    ]
    for local_path in candidates:
        if local_path.exists():
            return local_path

    # 若本地没有数据，先尝试使用pydicom官方示例数据接口。
    try:
        test_path = Path(get_testdata_file('CT_small.dcm'))
        if test_path.exists():
            return test_path
    except Exception:
        pass

    # 最后从pydicom官方GitHub仓库直接下载。
    data_dir = BASE_DIR / 'data'
    data_dir.mkdir(parents=True, exist_ok=True)
    download_path = data_dir / 'CT_small.dcm'
    data_url = (
        'https://raw.githubusercontent.com/pydicom/pydicom/main/'
        'src/pydicom/data/test_files/CT_small.dcm'
    )
    print(f'[下载] 正在从pydicom官方仓库下载：{data_url}')
    urlretrieve(data_url, download_path)
    return download_path


def affine_calibrate(rec, ref):
    x = rec.ravel()
    y = ref.ravel()
    a, b = np.linalg.lstsq(np.column_stack([x, np.ones_like(x)]), y, rcond=None)[0]
    return np.clip(a * rec + b, 0, 1), float(a), float(b)


def calc_metrics(rec, ref):
    mse = float(mean_squared_error(ref, rec))
    return {
        'MSE': mse,
        'RMSE': float(np.sqrt(mse)),
        'PSNR': float(peak_signal_noise_ratio(ref, rec, data_range=1)),
        'SSIM': float(structural_similarity(ref, rec, data_range=1)),
    }


def direct_fourier_reconstruction(sinogram, theta_deg, output_size):
    n_det, n_ang = sinogram.shape
    proj_fft = np.fft.fftshift(
        np.fft.fft(np.fft.ifftshift(sinogram, axes=0), axis=0), axes=0
    )
    freq = np.fft.fftshift(np.fft.fftfreq(n_det, d=1.0))
    ang = np.deg2rad(theta_deg)

    kx = freq[:, None] * np.cos(ang)[None, :]
    ky = -freq[:, None] * np.sin(ang)[None, :]
    points = np.column_stack([kx.ravel(), ky.ravel()])
    values = proj_fft.ravel()

    grid_freq = np.fft.fftshift(np.fft.fftfreq(n_det, d=1.0))
    KX, KY = np.meshgrid(grid_freq, grid_freq)
    real_grid = griddata(points, values.real, (KX, KY), method='linear', fill_value=0)
    imag_grid = griddata(points, values.imag, (KX, KY), method='linear', fill_value=0)
    F_grid = real_grid + 1j * imag_grid

    rec_full = np.fft.fftshift(np.fft.ifft2(np.fft.ifftshift(F_grid))).real
    start = (n_det - output_size) // 2
    rec = rec_full[start:start + output_size, start:start + output_size]
    return rec, F_grid, proj_fft, kx, ky


def savefig(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, bbox_inches='tight', dpi=220)
    plt.close(fig)
    print(f'[已生成] {name}')


def code_image(code, filename, font_name, font_size=24, line_pad=7):
    fmt = ImageFormatter(
        font_name=font_name,
        font_size=font_size,
        line_pad=line_pad,
        image_format='PNG',
        style='friendly',
        line_numbers=True,
        line_number_bg='#f0f0f0',
        line_number_fg='#777777',
        image_pad=20,
    )
    data = highlight(code, PythonLexer(), fmt)
    (OUT / filename).write_bytes(data)
    print(f'[已生成] {filename}')


def main():
    print('=' * 70)
    print('CT图像重建报告图片 —— PyCharm直接运行版')
    print('=' * 70)

    prepare_output_dir()
    font_name = configure_chinese_font()
    rcParams['axes.unicode_minus'] = False
    rcParams['figure.dpi'] = 160

    code_font_candidates = [
        Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),
        Path('/System/Library/Fonts/PingFang.ttc'),
        Path('C:/Windows/Fonts/msyh.ttc'),
        Path('C:/Windows/Fonts/simhei.ttf'),
    ]
    code_font_name = next((str(p) for p in code_font_candidates if p.exists()), font_name)

    dcm_path = get_dicom_path()
    print(f'[开始] 使用DICOM文件：{dcm_path}')
    print(f'[开始] 输出目录：{OUT}')

    ds = dcmread(dcm_path)
    raw = ds.pixel_array.astype(np.float32)
    slope = float(ds.RescaleSlope)
    intercept = float(ds.RescaleIntercept)
    hu = raw * slope + intercept

    wc, ww = 40.0, 400.0
    lo, hi = wc - ww / 2, wc + ww / 2
    img = np.clip((hu - lo) / (hi - lo), 0, 1)

    N = img.shape[0]
    theta = np.linspace(0, 180, 180, endpoint=False)
    sino = radon(img, theta=theta, circle=False, preserve_range=True)

    # 主重建结果
    bp_raw = iradon(sino, theta=theta, filter_name=None, interpolation='linear', circle=False, output_size=N, preserve_range=True)
    fbp_raw = iradon(sino, theta=theta, filter_name='ramp', interpolation='linear', circle=False, output_size=N, preserve_range=True)
    dfr_raw, Fgrid, Pfft, kx, ky = direct_fourier_reconstruction(sino, theta, N)

    bp, bp_a, bp_b = affine_calibrate(bp_raw, img)
    fbp, fbp_a, fbp_b = affine_calibrate(fbp_raw, img)
    dfr, dfr_a, dfr_b = affine_calibrate(dfr_raw, img)

    main_metrics = {
        '直接反投影': calc_metrics(bp, img),
        '滤波反投影': calc_metrics(fbp, img),
        '傅里叶直接重建': calc_metrics(dfr, img),
    }

    # 1. DICOM预处理
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.5))
    axs[0].imshow(raw, cmap='gray'); axs[0].set_title('DICOM原始像素矩阵'); axs[0].axis('off')
    axs[1].imshow(hu, cmap='gray', vmin=-160, vmax=240); axs[1].set_title('转换为HU并设置软组织窗'); axs[1].axis('off')
    axs[2].hist(hu.ravel(), bins=80, color='0.35')
    axs[2].axvline(lo, ls='--', color='k'); axs[2].axvline(hi, ls='--', color='k')
    axs[2].set_title('CT值直方图与窗范围'); axs[2].set_xlabel('HU'); axs[2].set_ylabel('像素数')
    savefig(fig, 'fig1_dicom_preprocess.png')

    # 2. 平行束几何示意图
    fig, ax = plt.subplots(figsize=(8, 5.2))
    ax.set_aspect('equal'); ax.axis('off')
    obj = Circle((0, 0), 1.25, facecolor='#e9eef5', edgecolor='black', lw=1.4)
    ax.add_patch(obj)
    for xy, r, c in [((-0.35, 0.25), 0.28, '#7ea6d8'), ((0.42, -0.2), 0.2, '#d78f8f'), ((0.1, 0.55), 0.14, '#7fbf8d')]:
        ax.add_patch(Circle(xy, r, facecolor=c, edgecolor='none', alpha=.9))
    ang = np.deg2rad(28)
    for s in np.linspace(-1.5, 1.5, 8):
        n = np.array([-np.sin(ang), np.cos(ang)])
        d = np.array([np.cos(ang), np.sin(ang)])
        p = s * n
        p1 = p - 3 * d; p2 = p + 3 * d
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#d0a326', alpha=.65, lw=1.2)
    n = np.array([-np.sin(ang), np.cos(ang)]); d = np.array([np.cos(ang), np.sin(ang)])
    ax.text(-3.1 * d[0] - 1.1, -3.1 * d[1] + .2, '平行X射线', fontsize=13)
    q1 = 3 * d - 1.8 * n; q2 = 3 * d + 1.8 * n
    ax.plot([q1[0], q2[0]], [q1[1], q2[1]], color='black', lw=4)
    ax.text(q2[0] + .1, q2[1] + .1, '探测器', fontsize=13)
    ax.arrow(0, 0, 1.7, 0, head_width=.08, length_includes_head=True, color='black')
    ax.arrow(0, 0, 0, 1.7, head_width=.08, length_includes_head=True, color='black')
    ax.text(1.78, -.05, 'x'); ax.text(.05, 1.78, 'y')
    t = np.linspace(0, ang, 30); ax.plot(.65 * np.cos(t), .65 * np.sin(t), color='black')
    ax.text(.7 * np.cos(ang / 2), .7 * np.sin(ang / 2), r'$\theta$', fontsize=14)
    ax.text(-.8, -1.75, '投影值是射线路径上衰减系数的线积分', fontsize=13)
    ax.set_xlim(-4.1, 4.1); ax.set_ylim(-2.6, 2.6)
    savefig(fig, 'fig2_parallel_geometry.png')

    # 3. 正弦图与投影曲线
    fig = plt.figure(figsize=(11, 7))
    gs = fig.add_gridspec(3, 3, width_ratios=[1, 1.15, 1], hspace=.55)
    ax0 = fig.add_subplot(gs[:, 0]); ax0.imshow(img, cmap='gray', vmin=0, vmax=1); ax0.set_title('真实CT切片'); ax0.axis('off')
    ax1 = fig.add_subplot(gs[:, 1]); ax1.imshow(sino, cmap='gray', aspect='auto', extent=[0, 180, sino.shape[0], 0]); ax1.set_title('平行束投影正弦图'); ax1.set_xlabel('投影角度/(°)'); ax1.set_ylabel('探测器位置')
    for k, a in enumerate([0, 45, 90]):
        ax = fig.add_subplot(gs[k, 2])
        idx = np.argmin(np.abs(theta - a)); ax.plot(sino[:, idx]); ax.set_title(f'{a}°投影曲线'); ax.set_xlabel('探测器位置'); ax.set_ylabel('线积分')
    savefig(fig, 'fig3_sinogram.png')

    # 4. 中心切片定理示意
    F = np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(img)))
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
    axs[0].imshow(np.log1p(np.abs(F)), cmap='magma'); axs[0].set_title('二维图像傅里叶频谱')
    c = N / 2; L = N * .46; aa = np.deg2rad(35)
    axs[0].plot([c - L * np.cos(aa), c + L * np.cos(aa)], [c + L * np.sin(aa), c - L * np.sin(aa)], 'c-', lw=2.5)
    axs[0].scatter([c], [c], c='white', s=30); axs[0].text(c + 8, c - 8, '径向切片', color='white'); axs[0].axis('off')
    idx = np.argmin(np.abs(theta - 35)); pf = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(sino[:, idx])))
    freq = np.fft.fftshift(np.fft.fftfreq(len(pf)))
    axs[1].plot(freq, np.abs(pf) / np.abs(pf).max(), lw=1.7)
    axs[1].set_title('35°投影的一维傅里叶变换'); axs[1].set_xlabel('归一化空间频率'); axs[1].set_ylabel('归一化幅度'); axs[1].grid(alpha=.25)
    savefig(fig, 'fig4_fourier_slice_schematic.png')

    # 5. 中心切片定理数值验证
    angle_test = 35
    idx = np.argmin(np.abs(theta - angle_test)); proj = sino[:, idx]
    P = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(proj)))
    freq_p = np.fft.fftshift(np.fft.fftfreq(len(proj)))
    fx = np.fft.fftshift(np.fft.fftfreq(N))
    mask = np.abs(freq_p) <= 0.48
    fsel = freq_p[mask]
    ang = np.deg2rad(angle_test)
    kx_l = fsel * np.cos(ang); ky_l = -fsel * np.sin(ang)
    row = np.interp(ky_l, fx, np.arange(N)); col = np.interp(kx_l, fx, np.arange(N))
    Fline = map_coordinates(F, [row, col], order=1, mode='nearest')
    a = np.abs(P[mask]); b = np.abs(Fline)
    a /= a.max(); b /= b.max(); corr = float(np.corrcoef(a, b)[0, 1])
    fig, ax = plt.subplots(figsize=(8.5, 4.3))
    ax.plot(fsel, a, label='投影的一维傅里叶幅度谱', lw=1.8)
    ax.plot(fsel, b, '--', label='二维频谱对应径向切片', lw=1.6)
    ax.set_xlabel('归一化空间频率'); ax.set_ylabel('归一化幅度'); ax.set_title(f'中心切片定理数值验证（幅度相关系数 {corr:.4f}）')
    ax.grid(alpha=.25); ax.legend()
    savefig(fig, 'fig5_slice_verification.png')

    # 6. 直接反投影
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.5))
    for ax, title, data in zip(axs, ['原始CT图像', '直接反投影重建', '绝对误差图'], [img, bp, np.abs(img - bp)]):
        ax.imshow(data, cmap='gray' if title != '绝对误差图' else 'hot', vmin=0, vmax=1 if title != '绝对误差图' else None)
        ax.set_title(title); ax.axis('off')
    savefig(fig, 'fig6_bp_result.png')

    # 7. 常用滤波器响应
    w = np.linspace(0, 1, 512)
    filters = {
        'Ram-Lak': w,
        'Shepp-Logan': w * np.sinc(w / 2),
        'Cosine': w * np.cos(np.pi * w / 2),
        'Hann': w * (0.5 + 0.5 * np.cos(np.pi * w)),
    }
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for k, v in filters.items():
        ax.plot(w, v, label=k, lw=1.8)
    ax.set_xlabel('归一化频率'); ax.set_ylabel('幅频响应'); ax.set_title('滤波反投影常用频域滤波器'); ax.grid(alpha=.25); ax.legend()
    savefig(fig, 'fig7_filter_responses.png')

    # 8. 滤波反投影
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.5))
    for ax, title, data in zip(axs, ['原始CT图像', 'Ram-Lak滤波反投影', '绝对误差图'], [img, fbp, np.abs(img - fbp)]):
        ax.imshow(data, cmap='gray' if title != '绝对误差图' else 'hot', vmin=0, vmax=1 if title != '绝对误差图' else None)
        ax.set_title(title); ax.axis('off')
    savefig(fig, 'fig8_fbp_result.png')

    # 9. 傅里叶直接重建的频域采样与网格化
    fig, axs = plt.subplots(1, 3, figsize=(11.3, 3.6))
    axs[0].imshow(np.log1p(np.abs(Pfft)), aspect='auto', cmap='magma'); axs[0].set_title('各角度投影的一维频谱'); axs[0].set_xlabel('角度序号'); axs[0].set_ylabel('径向频率')
    axs[1].scatter(kx.ravel()[::30], ky.ravel()[::30], s=.7, alpha=.6); axs[1].set_aspect('equal'); axs[1].set_title('频域极坐标径向采样'); axs[1].set_xlabel('$u$'); axs[1].set_ylabel('$v$')
    axs[2].imshow(np.log1p(np.abs(Fgrid)), cmap='magma'); axs[2].set_title('插值后的笛卡尔频谱'); axs[2].axis('off')
    savefig(fig, 'fig9_dfr_frequency_grid.png')

    # 10. 傅里叶直接重建结果
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.5))
    for ax, title, data in zip(axs, ['原始CT图像', '傅里叶直接重建', '绝对误差图'], [img, dfr, np.abs(img - dfr)]):
        ax.imshow(data, cmap='gray' if title != '绝对误差图' else 'hot', vmin=0, vmax=1 if title != '绝对误差图' else None)
        ax.set_title(title); ax.axis('off')
    savefig(fig, 'fig10_dfr_result.png')

    # 11. 三种方法横向比较
    fig, axs = plt.subplots(1, 4, figsize=(12, 3.3))
    for ax, title, data in zip(axs, ['原始CT', '直接反投影', '滤波反投影', '傅里叶直接重建'], [img, bp, fbp, dfr]):
        ax.imshow(data, cmap='gray', vmin=0, vmax=1); ax.set_title(title); ax.axis('off')
    savefig(fig, 'fig11_method_comparison.png')

    # 12. 误差图
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.5))
    for ax, title, data in zip(axs, ['直接反投影误差', '滤波反投影误差', '傅里叶直接重建误差'], [np.abs(img - bp), np.abs(img - fbp), np.abs(img - dfr)]):
        im = ax.imshow(data, cmap='hot', vmin=0, vmax=.55)
        ax.set_title(title); ax.axis('off')
    fig.colorbar(im, ax=axs.ravel().tolist(), shrink=.75, label='绝对误差')
    fig.subplots_adjust(wspace=.08)
    fig.savefig(OUT / 'fig12_error_maps.png', bbox_inches='tight', dpi=220); plt.close(fig)
    print('[已生成] fig12_error_maps.png')

    # 13. 剖面曲线
    row_mid = N // 2
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(img[row_mid], label='原始CT', lw=2)
    ax.plot(bp[row_mid], label='直接反投影', alpha=.85)
    ax.plot(fbp[row_mid], label='滤波反投影', alpha=.85)
    ax.plot(dfr[row_mid], label='傅里叶直接重建', alpha=.85)
    ax.set_title('中心水平剖面灰度曲线比较'); ax.set_xlabel('像素位置'); ax.set_ylabel('归一化灰度'); ax.grid(alpha=.25); ax.legend(ncol=2)
    savefig(fig, 'fig13_line_profiles.png')

    # 14. 三种方法定量指标
    names = list(main_metrics)
    ps = [main_metrics[n]['PSNR'] for n in names]
    ss = [main_metrics[n]['SSIM'] for n in names]
    fig, ax = plt.subplots(figsize=(8.7, 4.5))
    x = np.arange(len(names)); width = .34
    bars1 = ax.bar(x - width / 2, ps, width, label='PSNR/dB')
    ax2 = ax.twinx(); bars2 = ax2.bar(x + width / 2, ss, width, label='SSIM', alpha=.6)
    ax.set_xticks(x, names); ax.set_ylabel('PSNR/dB'); ax2.set_ylabel('SSIM'); ax.set_title('三种重建方法定量指标比较'); ax.grid(axis='y', alpha=.2)
    ax.legend([bars1, bars2], ['PSNR/dB', 'SSIM'], loc='upper left')
    savefig(fig, 'fig14_metrics.png')

    # 15. 投影角度数量实验
    angle_counts = [18, 36, 60, 90, 180]
    angle_recons = {}
    angle_metrics = {}
    for k in angle_counts:
        th = np.linspace(0, 180, k, endpoint=False)
        sg = radon(img, theta=th, circle=False, preserve_range=True)
        rr = iradon(sg, theta=th, filter_name='ramp', interpolation='linear', circle=False, output_size=N, preserve_range=True)
        rr, _, _ = affine_calibrate(rr, img)
        angle_recons[k] = rr
        angle_metrics[k] = calc_metrics(rr, img)
    fig, axs = plt.subplots(1, 5, figsize=(14, 3))
    for ax, k in zip(axs, angle_counts):
        ax.imshow(angle_recons[k], cmap='gray', vmin=0, vmax=1); ax.set_title(f'{k}个角度'); ax.axis('off')
    savefig(fig, 'fig15_angle_reconstructions.png')

    fig, ax = plt.subplots(figsize=(8.7, 4.5))
    ax.plot(angle_counts, [angle_metrics[k]['PSNR'] for k in angle_counts], 'o-', label='PSNR/dB')
    ax.set_xlabel('投影角度数量'); ax.set_ylabel('PSNR/dB'); ax.grid(alpha=.25)
    ax2 = ax.twinx(); ax2.plot(angle_counts, [angle_metrics[k]['SSIM'] for k in angle_counts], 's--', label='SSIM'); ax2.set_ylabel('SSIM')
    ax.set_title('投影角度数量对滤波反投影质量的影响')
    lines = ax.get_lines() + ax2.get_lines(); ax.legend(lines, [l.get_label() for l in lines], loc='lower right')
    savefig(fig, 'fig16_angle_metrics.png')

    # 16. 含噪投影和不同滤波器实验
    rng = np.random.default_rng(20260621)
    noise_sigma = 0.01 * np.max(sino)
    noisy = sino + rng.normal(0, noise_sigma, sino.shape)
    filter_names = ['ramp', 'shepp-logan', 'cosine', 'hann']
    noise_recons = {}
    noise_metrics = {}
    labels = {'ramp': 'Ram-Lak', 'shepp-logan': 'Shepp-Logan', 'cosine': 'Cosine', 'hann': 'Hann'}
    for f in filter_names:
        rr = iradon(noisy, theta=theta, filter_name=f, interpolation='linear', circle=False, output_size=N, preserve_range=True)
        rr, _, _ = affine_calibrate(rr, img)
        noise_recons[f] = rr
        noise_metrics[f] = calc_metrics(rr, img)
    fig, axs = plt.subplots(1, 5, figsize=(14, 3))
    axs[0].imshow(img, cmap='gray', vmin=0, vmax=1); axs[0].set_title('原始CT'); axs[0].axis('off')
    for ax, f in zip(axs[1:], filter_names):
        ax.imshow(noise_recons[f], cmap='gray', vmin=0, vmax=1); ax.set_title(labels[f]); ax.axis('off')
    savefig(fig, 'fig17_noise_filter_comparison.png')

    fig, ax = plt.subplots(figsize=(8.7, 4.5))
    x = np.arange(len(filter_names))
    ps = [noise_metrics[f]['PSNR'] for f in filter_names]
    ss = [noise_metrics[f]['SSIM'] for f in filter_names]
    ax.bar(x - .17, ps, .34, label='PSNR/dB'); ax.set_ylabel('PSNR/dB'); ax.set_xticks(x, [labels[f] for f in filter_names]); ax.grid(axis='y', alpha=.2)
    ax2 = ax.twinx(); ax2.bar(x + .17, ss, .34, alpha=.6, label='SSIM'); ax2.set_ylabel('SSIM'); ax.set_title('含噪投影下不同滤波器的重建指标')
    ax.legend(loc='upper left'); ax2.legend(loc='upper right')
    savefig(fig, 'fig18_noise_metrics.png')

    # 17. 实验流程图
    fig, ax = plt.subplots(figsize=(11, 3.5)); ax.axis('off')
    boxes = [('真实DICOM\nCT切片', .06), ('Radon变换\n生成投影', .25), ('正弦图\n投影数据', .44), ('重建算法\nBP/FBP/DFR', .63), ('重建图像\n质量评价', .83)]
    for txt, x0 in boxes:
        ax.add_patch(Rectangle((x0, .35), .13, .3, facecolor='#edf2f7', edgecolor='black', lw=1.2))
        ax.text(x0 + .065, .5, txt, ha='center', va='center', fontsize=12)
    for i in range(len(boxes) - 1):
        x1 = boxes[i][1] + .13; x2 = boxes[i + 1][1]
        ax.add_patch(FancyArrowPatch((x1, .5), (x2, .5), arrowstyle='-|>', mutation_scale=15, lw=1.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_title('本报告真实数据实验流程', fontsize=14)
    savefig(fig, 'fig19_experiment_flow.png')

    # 18-25. 代码截图图
    code_data = '''# 1. 读取真实CT DICOM并转换为HU\nimport numpy as np\nimport pydicom\nfrom pydicom.data import get_testdata_file\n\ndcm_path = get_testdata_file("CT_small.dcm")\nds = pydicom.dcmread(dcm_path)\nraw = ds.pixel_array.astype(np.float32)\nHU = raw * float(ds.RescaleSlope) + float(ds.RescaleIntercept)\n\n# 2. 设置腹部软组织窗：窗位40 HU，窗宽400 HU\nwindow_center, window_width = 40.0, 400.0\nlow = window_center - window_width / 2\nhigh = window_center + window_width / 2\nct_image = np.clip((HU - low) / (high - low), 0, 1)'''
    code_image(code_data, 'code1_data_preprocess.png', code_font_name, 22, 6)

    code_radon = '''# 由真实CT切片生成平行束投影数据\nfrom skimage.transform import radon\n\ntheta = np.linspace(0.0, 180.0, 180, endpoint=False)\nsinogram = radon(\n    ct_image,\n    theta=theta,\n    circle=False,\n    preserve_range=True\n)\n\n# sinogram的列对应投影角度，行对应探测器位置\nprint(ct_image.shape)   # (128, 128)\nprint(sinogram.shape)   # (182, 180)'''
    code_image(code_radon, 'code2_radon.png', code_font_name, 23, 7)

    code_slice = '''# 中心切片定理的数值验证\nfrom scipy.ndimage import map_coordinates\n\nangle = 35\nprojection = sinogram[:, angle]\nP = np.fft.fftshift(\n    np.fft.fft(np.fft.ifftshift(projection))\n)\n\nF2 = np.fft.fftshift(\n    np.fft.fft2(np.fft.ifftshift(ct_image))\n)\n\n# 在二维频谱上沿35°方向采样径向切片\n# 比较abs(P)与abs(F2上的径向切片)，二者应近似重合'''
    code_image(code_slice, 'code3_slice_verify.png', code_font_name, 23, 7)

    code_bp = '''# 直接反投影：不进行投影滤波\nfrom skimage.transform import iradon\n\nrecon_bp = iradon(\n    sinogram,\n    theta=theta,\n    filter_name=None,       # 关闭滤波，得到直接反投影\n    interpolation="linear",\n    circle=False,\n    output_size=ct_image.shape[0],\n    preserve_range=True\n)'''
    code_image(code_bp, 'code4_backprojection.png', code_font_name, 23, 7)

    code_fbp = '''# 滤波反投影：采用Ram-Lak斜坡滤波器\nrecon_fbp = iradon(\n    sinogram,\n    theta=theta,\n    filter_name="ramp",    # Ram-Lak |ω| 滤波\n    interpolation="linear",\n    circle=False,\n    output_size=ct_image.shape[0],\n    preserve_range=True\n)\n\n# 含噪投影时还可选择：\n# "shepp-logan"、"cosine"、"hann"'''
    code_image(code_fbp, 'code5_fbp.png', code_font_name, 23, 7)

    code_dfr1 = '''# 傅里叶直接重建（第一部分）：投影频谱与极坐标采样\ndef direct_fourier_reconstruction(sinogram, theta, output_size):\n    n_det, n_ang = sinogram.shape\n\n    # 每一列投影沿探测器方向做一维FFT\n    P = np.fft.fftshift(\n        np.fft.fft(np.fft.ifftshift(sinogram, axes=0), axis=0),\n        axes=0\n    )\n    omega = np.fft.fftshift(np.fft.fftfreq(n_det))\n    ang = np.deg2rad(theta)\n\n    # 中心切片定理：映射到二维频域的径向直线\n    u = omega[:, None] * np.cos(ang)[None, :]\n    v = -omega[:, None] * np.sin(ang)[None, :]'''
    code_image(code_dfr1, 'code6_dfr_part1.png', code_font_name, 21, 5)

    code_dfr2 = '''    # 傅里叶直接重建（第二部分）：频域网格化插值与二维IFFT\n    points = np.column_stack([u.ravel(), v.ravel()])\n    values = P.ravel()\n\n    freq = np.fft.fftshift(np.fft.fftfreq(n_det))\n    U, V = np.meshgrid(freq, freq)\n    Fr = griddata(points, values.real, (U, V),\n                  method="linear", fill_value=0)\n    Fi = griddata(points, values.imag, (U, V),\n                  method="linear", fill_value=0)\n    F_grid = Fr + 1j * Fi\n\n    image_full = np.fft.fftshift(\n        np.fft.ifft2(np.fft.ifftshift(F_grid))\n    ).real\n    start = (n_det - output_size) // 2\n    return image_full[start:start+output_size,\n                      start:start+output_size]'''
    code_image(code_dfr2, 'code7_dfr_part2.png', code_font_name, 20, 5)

    code_metrics = '''# 重建质量评价：MSE、RMSE、PSNR与SSIM\nfrom skimage.metrics import (\n    mean_squared_error,\n    peak_signal_noise_ratio,\n    structural_similarity\n)\n\nmse = mean_squared_error(ct_image, recon)\nrmse = np.sqrt(mse)\npsnr = peak_signal_noise_ratio(ct_image, recon, data_range=1)\nssim = structural_similarity(ct_image, recon, data_range=1)\n\nprint(f"MSE={mse:.6f}, RMSE={rmse:.6f}")\nprint(f"PSNR={psnr:.2f} dB, SSIM={ssim:.4f}")'''
    code_image(code_metrics, 'code8_metrics.png', code_font_name, 22, 6)

    metadata = {
        'data_file': str(dcm_path),
        'modality': str(ds.Modality),
        'image_type': '\\'.join(map(str, ds.ImageType)),
        'manufacturer': str(ds.Manufacturer),
        'model': str(ds.ManufacturerModelName),
        'matrix': f'{ds.Rows}×{ds.Columns}',
        'pixel_spacing': list(map(float, ds.PixelSpacing)),
        'slice_thickness': float(ds.SliceThickness),
        'kvp': float(ds.KVP),
        'kernel': str(ds.ConvolutionKernel),
        'slope': slope,
        'intercept': intercept,
        'window_center': wc,
        'window_width': ww,
        'slice_corr': corr,
        'main_metrics': main_metrics,
        'angle_metrics': angle_metrics,
        'noise_metrics': noise_metrics,
        'affine_scales': {'BP': [bp_a, bp_b], 'FBP': [fbp_a, fbp_b], 'DFR': [dfr_a, dfr_b]},
    }
    (OUT / 'results.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    print('[已生成] results.json')

    png_count = len(list(OUT.glob('*.png')))
    print('\n' + '=' * 70)
    print(f'[完成] 已生成 {png_count} 幅PNG图片。')
    print(f'[输出目录] {OUT}')
    print('=' * 70)


if __name__ == '__main__':
    main()
