# run_all_arms.ps1
$arm_list = @(
    'baseline',
    'select',
    'summary',
    'map',
    'economy',
    'turn',
    'discover_top_quarter',
    'supplied_top_quarter',
    'discover_minimap',
    'supplied_minimap',
    'text_config',
    'watch_config',
    'canvas_text_v2',
    'canvas_watch_v2',
    'empty_config',
    'economy_config',
    'exp_top_quarter_economy',
    'exp_top_quarter_map',
    'exp_minimap_economy',
    'exp_minimap_map'
)

$experiment_dir = "qwen_experiment"
$output_dir = "experiment_bootstrap"

# 确保输出目录存在
New-Item -ItemType Directory -Path $output_dir -Force | Out-Null

# 确保每个 arm 的运行目录存在（如果不存在，脚本会报错，但你应已准备好）
foreach ($arm in $arm_list) {
    $run_dir = "$experiment_dir/runs/$arm"
    $output_file = "$output_dir/1302.$arm.raw.jsonl"
    $error_file = "$output_dir/1302.$arm.stderr.txt"

    Write-Host "正在处理 $arm ..."

    # 构建命令
    $cmd = "python -X utf8 -m qwen_experiment.dev_scores `"$run_dir`" > `"$output_file`" 2> `"$error_file`""

    # 执行命令
    Invoke-Expression $cmd

    # 检查错误
    if (Test-Path $error_file) {
        Write-Host "❌ $arm 失败，查看错误日志：`$error_file" -ForegroundColor Red
        Get-Content $error_file -ErrorAction SilentlyContinue
        Write-Host "❌ 终止执行" -ForegroundColor Red
        break
    } else {
        Write-Host "✅ $arm 完成" -ForegroundColor Green
    }
}
