param(
    [string]$CaseDir,
    [ValidateSet('4','8')] [string]$Judge
)

$targetDir = Join-Path $CaseDir "review/$Judge"
if (Test-Path $targetDir) {
    Write-Host "Directory $targetDir already exists. Skipping."
    return
}
New-Item -ItemType Directory -Force -Path $targetDir | Out-Null

Copy-Item -LiteralPath "$CaseDir/prompt.txt" -Destination "$targetDir/prompt.txt"

$im = (Get-Content -Raw -Encoding utf8 "$CaseDir/image.txt").Trim()

python -X utf8 -u -c "import sys;from pathlib import Path;from local_harness import Registry;from kpl_lab.vision import ask_images;r=Registry();r.add_tool('see','同局原帧复核已冻结的机会',{'type':'object'},ask_images);p=Path(sys.argv[2]);print(r.invoke('see',dict(model='qwen3-vl:'+sys.argv[1]+'b-instruct-q4_K_M',prompt=(p/'prompt.txt').read_text(encoding='utf-8-sig'),images=[sys.argv[3]],log_path=str(p))))" $Judge $targetDir $im > "$targetDir/response.txt" 2> "$targetDir/error.txt"
