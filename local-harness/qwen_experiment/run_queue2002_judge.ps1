param(
    [ValidateSet('4','8')] [string]$Judge
)

$csvPath = "experiment_bootstrap/2002.disputes_sorted.tsv"
$queueDir = "qwen_experiment/rechecks/batch2002"

# 读取CSV，使用制表符分隔，不指定Header（因为文件已有表头）
$rowArray = Import-Csv -Delimiter ([char]9) $csvPath -Header "config","size","mode","n","item","opportunity","criterion","rating_4","evidence_4","rating_8","evidence_8","image" | Select-Object -Skip 2

foreach ($row in $rowArray) {
    # 构造key和dir
    $key = $($row.config + '_' + $row.size + '_' + $row.mode + '_' + $row.n + '_' + $row.item + '_' + $row.opportunity)
    $dir = Join-Path $queueDir $key

    # 检查裁判目录是否已存在（跳过）
    $judgeDir = Join-Path $dir "review/$Judge"
    if (Test-Path $judgeDir) {
        Write-Host "Already judged: $key"
        continue
    }

    # 检查必要文件是否存在
    $promptPath = Join-Path $dir "prompt.txt"
    $imagePath = Join-Path $dir "image.txt"
    
    if (-not (Test-Path $promptPath) -or -not (Test-Path $imagePath)) {
Write-Warning $dir
        continue
    }

    # 执行已有脚本
    & ./qwen_experiment/queue_judge.ps1 -CaseDir $dir -Judge $Judge
}
