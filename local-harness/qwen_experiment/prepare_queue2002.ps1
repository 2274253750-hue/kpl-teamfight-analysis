param([int]$RowIndex)
$row=@(Import-Csv -Delimiter ([char]9) experiment_bootstrap/2002.disputes_sorted.tsv)[$RowIndex]
$key=($row.config,$row.size,$row.mode,$row.n,$row.item,$row.opportunity) -join '_'
$dir="qwen_experiment/rechecks/batch2002/$key"
if(Test-Path -LiteralPath $dir){throw 'new packet directory expected'}
New-Item -ItemType Directory -Path $dir -Force|Out-Null
$instruction=Get-Content -Encoding utf8 experiment_bootstrap/1951.review_prompt.txt -Tail 1
$width=(Get-Content -Raw -Encoding utf8 experiment_bootstrap/2004.response.txt|ConvertFrom-Json).width
$budget=(Get-Content -Raw -Encoding utf8 experiment_bootstrap/2005.response.txt|ConvertFrom-Json).max_total_ocr_chars
python -X utf8 -c "from pathlib import Path;import sys,json;from local_harness import Registry;from qwen_experiment.make_case_sheet import make_case_sheet;r=Registry();r.add_tool('sheet','复核真实拼图',{'type':'object'},make_case_sheet);b=json.loads(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')));print(r.invoke('sheet',dict(bundle=b,item_image=sys.argv[2],dest=sys.argv[3],width=int(sys.argv[4]))))" "qwen_experiment/rechecks/queue2002_inputs/$key.json" $row.image "$dir/sheet" $width > "$dir/image.txt" 2> "$dir/sheet.stderr.txt"
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
python -X utf8 -c "from pathlib import Path;import sys,json;from local_harness import Registry;from qwen_experiment.evidence_lines import evidence_lines;from qwen_experiment.packet_text import packet_text;r=Registry();r.add_tool('facts','实际OCR和原帧记录',{'type':'object'},evidence_lines);r.add_tool('prompt','本地冻结分项评审请求',{'type':'object'},packet_text);b=json.loads(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')));t=Path('experiment_bootstrap/2023.response.txt').read_text(encoding='utf-8-sig').strip();print(r.invoke('prompt',dict(criterion=b['criterion'],evidence=json.loads(r.invoke('facts',dict(bundle=b,cache_dir='qwen_experiment/active_ocr/formal_export_rechecks',budget=int(sys.argv[2])))),template=t,instruction=sys.argv[3])))" "qwen_experiment/rechecks/queue2002_inputs/$key.json" $budget $instruction > "$dir/prompt.txt" 2> "$dir/prompt.stderr.txt"
exit $LASTEXITCODE
