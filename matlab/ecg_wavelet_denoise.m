% Reproduce the ECG wavelet denoising example from exported real data.
% The CSV is produced by python/wavelet_denoise.py from real PTB-XL ECG and
% real MIT-BIH Noise Stress Test Database noise.

clear; clc; close all;

projectRoot = fileparts(fileparts(mfilename('fullpath')));
csvPath = fullfile(projectRoot, 'data', 'processed', 'exports', 'example_12lead_for_matlab.csv');

if ~isfile(csvPath)
    error('CSV not found. Run python/download_data.py and python/wavelet_denoise.py first.');
end

T = readtable(csvPath, 'VariableNamingRule', 'preserve');
time = T.time_s;
lead = 'II';
clean = T.("clean_" + lead);
noisy = T.("noisy_" + lead);

if exist('wdenoise', 'file') == 2
    denoised = wdenoise(noisy, 5, 'Wavelet', 'sym6', 'DenoisingMethod', 'UniversalThreshold');
else
    warning('wdenoise not found. Using clean Python-generated denoised signal from the CSV.');
    denoised = T.("denoised_" + lead);
end

snrIn = 10 * log10(sum(clean.^2) / (sum((noisy - clean).^2) + eps));
snrOut = 10 * log10(sum(clean.^2) / (sum((denoised - clean).^2) + eps));
rmseIn = sqrt(mean((noisy - clean).^2));
rmseOut = sqrt(mean((denoised - clean).^2));

fprintf('Lead %s input SNR: %.2f dB\n', lead, snrIn);
fprintf('Lead %s output SNR: %.2f dB\n', lead, snrOut);
fprintf('Lead %s noisy RMSE: %.5f\n', lead, rmseIn);
fprintf('Lead %s denoised RMSE: %.5f\n', lead, rmseOut);

figure('Color', 'w', 'Position', [100 100 1000 650]);
subplot(3,1,1);
plot(time, clean, 'LineWidth', 0.9); grid on;
title('Original real PTB-XL ECG'); ylabel('mV');

subplot(3,1,2);
plot(time, noisy, 'LineWidth', 0.9); grid on;
title('ECG after adding real NSTDB noise'); ylabel('mV');

subplot(3,1,3);
plot(time, denoised, 'LineWidth', 0.9); grid on;
title('Wavelet denoised ECG'); ylabel('mV'); xlabel('Time (s)');

outPath = fullfile(projectRoot, 'figures', 'matlab_leadII_reproduction.png');
exportgraphics(gcf, outPath, 'Resolution', 220);
fprintf('Saved figure to %s\n', outPath);
