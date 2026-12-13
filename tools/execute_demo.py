"""Execute the model cells and record real outputs using installed dependencies."""
import contextlib
import io
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
notebook_path=root/'notebooks/model_demo.ipynb'
nb=json.loads(notebook_path.read_text(encoding='utf-8'))
scope={'display': print}
count=0
for cell in nb['cells']:
    if cell['cell_type']!='code':
        continue
    source=''.join(cell['source'])
    if source.startswith('%pip'):
        continue
    count+=1
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream):
        exec(compile(source,'<model_demo>','exec'),scope)
    cell['execution_count']=count
    cell['outputs']=[{'output_type':'stream','name':'stdout','text':stream.getvalue().splitlines(True)}]
    print(stream.getvalue())
notebook_path.write_text(json.dumps(nb,ensure_ascii=False,indent=2),encoding='utf-8')
if 'frame' in scope:
    scope['frame'].to_csv(root/'docs/model_examples_results.csv',index=False,encoding='utf-8-sig')
