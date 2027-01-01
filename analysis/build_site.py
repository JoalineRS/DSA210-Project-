"""Create self-contained GitHub Pages HTML from the generated analysis data."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
template=(root/'analysis/site_template.html').read_text(encoding='utf-8')
data=(root/'docs/data.js').read_text(encoding='utf-8').replace('</script','<\\/script')
assert template.count('/*__DATA__*/')==1
(root/'docs/index.html').write_text(template.replace('/*__DATA__*/',data),encoding='utf-8')
print('Website built: docs/index.html')
