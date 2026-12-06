import os
from pathlib import Path
import sys
import nbformat as n
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ['JUPYTER_DATA_DIR'] = str(ROOT / '.cache/jupyter')
os.environ['JUPYTER_RUNTIME_DIR'] = str(ROOT / '.cache/jupyter/runtime')
os.environ['IPYTHONDIR'] = str(ROOT / '.cache/ipython')
os.environ['MPLCONFIGDIR'] = str(ROOT / '.cache/matplotlib')
(ROOT / '.cache/jupyter/runtime').mkdir(parents=True, exist_ok=True)
from ipykernel.kernelspec import install
install(prefix=str(ROOT / '.venv'), kernel_name='fraudguard')

notebooks = {
'01_eda': [('md', 'PaySim exploratory analysis\n\nA seeded 20% Bernoulli working sample preserves time order and approximates the original class prevalence. All exploratory tables and plots below describe the working sample.'),
('code', """import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from ml.preprocessing import sample_data
sns.set_theme(style='whitegrid', palette='deep')
file = Path('data/processed/sample.csv')
data = pd.read_csv(file) if file.exists() else sample_data()[0]
print('Shape', data.shape, '| Duplicate rows', data.duplicated().sum())
display(pd.DataFrame({'type':data.dtypes.astype(str), 'missing':data.isna().sum()}))
display(data.describe().T)
display(data.groupby('isFraud').amount.describe())"""),
('code', """fig, axes = plt.subplots(2,3,figsize=(15,8),layout='constrained')
counts = data.isFraud.value_counts().sort_index()
axes[0,0].bar(['Legitimate','Fraud'],counts,color=['#496dcc','#d55671'])
axes[0,0].set(title='Class imbalance',ylabel='Transactions',yscale='log')
axes[0,1].hist(np.log1p(data.amount),bins=60,color='#496dcc')
axes[0,1].set(title='Transaction amount',xlabel='log(1 + amount)',ylabel='Transactions')
rates=data.groupby('type').isFraud.mean().mul(100).sort_values()
axes[0,2].barh(rates.index,rates)
axes[0,2].set(title='Labeled fraud by type',xlabel='Share of type (%)')
hourly=data.groupby('step').isFraud.agg(['size','sum'])
axes[1,0].plot(hourly.index,hourly['size'],label='All transactions')
axes[1,0].set(title='Transaction activity by hour',xlabel='Elapsed hour',ylabel='Transactions')
axes[1,1].plot(hourly.index,hourly['sum'],color='#d55671')
axes[1,1].set(title='Fraud activity by hour',xlabel='Elapsed hour',ylabel='Labeled frauds')
sns.boxplot(x=data.isFraud,y=np.log1p(data.oldbalanceOrg),ax=axes[1,2],showfliers=False)
axes[1,2].set(title='Sender opening balances',xlabel='Fraud label',ylabel='log(1 + balance)')
fig.savefig('reports/figures/eda_overview.png',dpi=160)
plt.show()
corr=data.select_dtypes('number').corr()
fig, ax=plt.subplots(figsize=(9,7),layout='constrained')
sns.heatmap(corr,cmap='vlag',center=0,ax=ax)
ax.set_title('Numeric feature correlations')
fig.savefig('reports/figures/eda_correlation.png',dpi=160)
plt.show()
q1,q3=data.amount.quantile([.25,.75])
outer=q3+1.5*(q3-q1)
print(f'{100*data.isFraud.mean():.3f}% labeled fraud. Highest sampled type-specific fraud rate: {rates.idxmax()} ({rates.max():.3f}%).')
print(f'{(data.amount > outer).sum():,} amounts exceed the upper Tukey fence of {outer:,.2f}.')
print('Zero opening balances by label:')
display(data.assign(zero_balance=data.oldbalanceOrg.eq(0)).groupby('isFraud').zero_balance.mean())""")],
'02_preprocessing':[('md','Pre-transaction features\n\nExclude generated fraud flags, account IDs and closing balances. Partition full hours chronologically. Fit encoders and any resampling within training folds.'),
('code',"""import json
from pathlib import Path
import pandas as pd
from ml.feature_engineering import engineer
sample=pd.read_csv('data/processed/sample.csv')
partitions=json.loads(Path('models/metrics.json').read_text())['dataset']['splits']
display(pd.DataFrame(partitions))
print('The fresh test window uses different source rows from the original sample.')
display(engineer(sample.head()))""")],
'03_model_training':[('md','Training and model selection\n\nRun the reproducible training entry point with python -m ml.train. This notebook reads the saved expanding-window trials and validation results for review.'),
('code',"""import json
from pathlib import Path
import pandas as pd
metrics=json.loads(Path('models/metrics.json').read_text())
display(pd.DataFrame([{'algorithm':r['algorithm'],**trial} for r in metrics['comparison'] for trial in r['validation']['trials']]))
display(pd.DataFrame([{'algorithm':r['algorithm'],**r['validation']['metrics']} for r in metrics['comparison']]))""")],
'04_model_evaluation':[('md','Chronological holdout evaluation\n\nThe deployed family is Random Forest. Its thresholds come from validation. The reported metrics use an independent later test interval.'),
('code',"""import pandas as pd
from IPython.display import Image,display
display(pd.read_csv('models/model_comparison.csv'))
for name in ('roc_curves','precision_recall_curves','confusion_matrices','validation_threshold'):
    display(Image(filename=f'reports/figures/{name}.png'))""")],
'05_explainable_ai':[('md','Explainable risk scores\n\nSigned SHAP values describe movements from the small training-background baseline. Features can share attribution when correlated.'),
('code',"""from ml.predict import Predictor
from ml.feature_engineering import FIELDS
import pandas as pd
predictor=Predictor()
value=pd.read_csv('data/samples/sample_transactions.csv').iloc[0][FIELDS].to_dict()
print('Risk score',predictor.score([value])[0])
display(pd.DataFrame(predictor.explainer.local(value)))
display(pd.DataFrame(predictor.metrics['importance']))""")],
}
for name, items in notebooks.items():
    book = n.v4.new_notebook(cells=[n.v4.new_markdown_cell(text) if kind == 'md' else n.v4.new_code_cell(text) for kind,text in items])
    out = ROOT / 'notebooks' / f'{name}.ipynb'
    n.write(book,out)
    if '--write-only' not in sys.argv:
        NotebookClient(book, timeout=240, kernel_name='fraudguard', resources={'metadata':{'path':str(ROOT)}}).execute()
        n.write(book,out)
        print('Executed',out.name,flush=True)
