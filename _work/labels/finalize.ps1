$ErrorActionPreference = 'Stop'
$workspace = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$results = Join-Path $workspace '可视化分析结果'
$archive = Join-Path $workspace '_work/archive_4b'
$tasks = @()
foreach ($scale in '4B', '8B') {
    $target = Join-Path $results $scale
    $videos = @(Get-ChildItem -LiteralPath $target -Filter '*.mp4' -File)
    if ($videos.Count -ne 13) { throw "$scale 文件数为 $($videos.Count)" }
    foreach ($i in 1..13) {
        $n = '{0:D2}' -f $i
        $receipt = Get-Content -LiteralPath (Join-Path $PSScriptRoot "$scale/$n.json") -Raw -Encoding utf8 | ConvertFrom-Json
        $evidenceDir = if ($scale -eq '4B') { '_work/qa' } else { '_work/8b/qa' }
        $original = Get-Content -LiteralPath (Join-Path $workspace "$evidenceDir/$n.media.json") -Raw -Encoding utf8 | ConvertFrom-Json
        $expected = $n + '_Qwen3-VL-' + $scale + '_' + $original.file.Substring(3)
        $video = Get-Item -LiteralPath (Join-Path $target $expected)
        if ($video.Name -ne (Split-Path $receipt.file -Leaf) -or $video.Length -ne $receipt.bytes -or (Get-FileHash -LiteralPath $video.FullName).Hash -ne $receipt.sha256 -or $receipt.frames -ne $original.frames) {
            throw "交付元数据不一致 $n $scale"
        }
        if ($scale -eq '8B' -and $receipt.sha256 -ne $original.sha256) {
            throw "8B原始编码已变化 $n"
        }
        if ($scale -eq '4B') {
            $src = Join-Path $results $original.file
            $dst = Join-Path $archive $original.file
            if (Test-Path -LiteralPath $src) {
                if ((Test-Path -LiteralPath $dst) -or (Get-FileHash -LiteralPath $src).Hash -ne $original.sha256) { throw "初版归档冲突 $n" }
                $tasks += [PSCustomObject]@{Source=$src; Destination=$dst; Hash=$original.sha256}
            } elseif (-not (Test-Path -LiteralPath $dst) -or (Get-FileHash -LiteralPath $dst).Hash -ne $original.sha256) {
                throw "找不到初版证据 $n"
            }
        }
    }
}
New-Item -ItemType Directory -Path $archive -Force | Out-Null
foreach ($job in $tasks) {
    Move-Item -LiteralPath $job.Source -Destination $job.Destination -ErrorAction Stop
    if ((Get-FileHash -LiteralPath $job.Destination).Hash -ne $job.Hash) { throw '归档哈希不一致' }
}
$actual = @(Get-ChildItem -LiteralPath $results -Recurse -File -Filter '*.mp4')
if ($actual.Count -ne 26) { throw "交付目录共 $($actual.Count) 个MP4" }
Write-Output "核验26个型号标记成片，归档 $($tasks.Count) 个原始4B文件。"
