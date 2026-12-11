$baseDir = "qwen_experiment"
$targetDir = "qwen_experiment/select_v1_ocr"
$validSeries = @("01", "02", "03", "07", "08", "09")
$arms = @("baseline", "select")

# 确保目标目录存在
if (-not (Test-Path $targetDir)) {
    New-Item -ItemType Directory -Path $targetDir -Force
}

foreach ($arm in $arms) {
    $armDir = Join-Path $baseDir $arm
    if (-not (Test-Path $armDir)) { continue }

    foreach ($group in Get-ChildItem -Path $armDir -Directory -Recurse | Where-Object { $_.Name -like "*/*/*" }) {
        $groupDir = $group.FullName
        $groupNum = $group.Name -replace '^.*?/(\d+)', '$1'
        if (-not ($groupNum -match '^\d+$')) { continue }

        foreach ($series in $validSeries) {
            $seriesDir = Join-Path $groupDir $series
            if (-not (Test-Path $seriesDir)) { continue }

            $outputSubDir = Join-Path $targetDir $arm $groupNum $series
            if (-not (Test-Path $outputSubDir)) {
                New-Item -ItemType Directory -Path $outputSubDir -Force
            }

            # 枚举所有 V1 帧图片
            $frameFiles = Get-ChildItem -Path $seriesDir -Filter "*.jpg" -Recurse | Where-Object {
                $_.FullName -match "V1/frames/.*\.jpg"
            }

            foreach ($frame in $frameFiles) {
                $frameName = $frame.BaseName
                $outputFile = Join-Path $outputSubDir "$($frameName).ocr.json"
                $stderrFile = Join-Path "experiment_bootstrap" "1205.$($arm).$($groupNum).$series.$($frameName).stderr.txt"

                # 跳过已存在的有效回执
                if (Test-Path $outputFile -and (Get-Content -Path $outputFile -Raw -ErrorAction SilentlyContinue)) {
                    Write-Host "跳过: $outputFile (已有有效回执)"
                    continue
                }

                # 跳过非真实开发片
                if (-not ($series -in $validSeries)) {
                    Write-Host "跳过: $frame (非真实开发片)"
                    continue
                }

                Write-Host "处理: $($frame.FullName)"

                # 设置环境变量（保留原 PYTHONPATH）
                $startPythonPath = $env:PYTHONPATH
                $env:PYTHONPATH = (Resolve-Path 'kpl_lab/ocr_vendor').Path

                # 执行 rapidocr 调用
                python -X utf8 -c "
import sys;
from local_harness import Registry, load_plugin;
r = Registry();
load_plugin('kpl_lab/rapidocr_tool.py', r);
result = r.invoke('rapidocr', dict(image_path=sys.argv[1]));
print(result)
" $frame.FullName > $outputFile 2> $stderrFile

                # 恢复 PYTHONPATH
                $env:PYTHONPATH = $startPythonPath
            }
        }
    }
}
