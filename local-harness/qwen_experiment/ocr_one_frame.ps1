param([string]$image,[string]$out)

$env:PYTHONPATH = (Resolve-Path 'kpl_lab/ocr_vendor').Path

& python -X utf8 -c "
import sys
from local_harness import Registry, load_plugin
r = Registry()
load_plugin('kpl_lab/rapidocr_tool.py', r)
result = r.invoke('rapidocr', dict(image_path=sys.argv[1]))
print(result)
" $image > $out 2>&1
