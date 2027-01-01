"""Create self-contained GitHub Pages HTML from the generated analysis data."""
from pathlib import Path
import json
import pandas as pd

root = Path(__file__).resolve().parents[1]
template = (root / 'analysis/site_template.html').read_text(encoding='utf-8')
data = (root / 'docs/data.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
forecast = {
    'model': json.loads((root / 'results/forecast_model.json').read_text(encoding='utf-8')),
    'predictions': pd.read_csv(root / 'results/forecast_predictions.csv').to_dict(orient='records'),
    'metrics': pd.read_csv(root / 'results/forecast_metrics.csv').to_dict(orient='records'),
}
forecast_js = 'window.FORECAST_DATA = ' + json.dumps(forecast, ensure_ascii=False, allow_nan=False).replace('</script', '<\\/script') + ';'
assert template.count('/*__DATA__*/') == template.count('/*__FORECAST__*/') == 1
(root / 'docs/index.html').write_text(template.replace('/*__DATA__*/', data).replace('/*__FORECAST__*/', forecast_js), encoding='utf-8')
print('Website built: docs/index.html')
