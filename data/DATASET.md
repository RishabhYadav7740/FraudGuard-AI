# PaySim dataset

Original publication by Edgar López-Rojas through Kaggle. [PaySim dataset](https://www.kaggle.com/datasets/ealaxi/paysim1)

The Kaggle dataset metadata reports CC BY-SA 4.0. Preserve attribution and comply with ShareAlike if distributing adapted dataset material. Raw data and the training working sample stay outside Git. The small projected simulation and sample CSVs are derived from PaySim and distributed under CC BY-SA 4.0 with attribution. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

The unmodified CSV contains 6,362,620 transactions and 11 fields. There are 8,213 labeled frauds (0.1291%). The simulator draws on aggregate patterns from a real mobile money service and injects fraudulent behaviors. It uses undisclosed currency units and roughly a month of elapsed time. The file SHA-256 is `16910f90577b0d981bf8ff289714510bb89bc71bff7d3f220f024e287e4eea6b`.

| Original field | Description | Used online |
| --- | --- | --- |
| step | Elapsed simulation hour | Hour-of-day transformed |
| type | CASH_IN, CASH_OUT, DEBIT, PAYMENT or TRANSFER | Yes |
| amount | Amount in undisclosed units | Yes |
| nameOrig, nameDest | Origin and destination account identifiers | Excluded |
| oldbalanceOrg, oldbalanceDest | Opening origin and destination balances | Yes |
| newbalanceOrig, newbalanceDest | Closing balances | Excluded |
| isFraud | Simulator-injected fraud label | Target |
| isFlaggedFraud | Simulator rule flag | Excluded |

The original 10% Bernoulli working sample retained 635,359 rows and 803 frauds. It supplies 442,894 training rows in hours 1–322 and 95,536 validation rows in hours 323–376. The current holdout covers elapsed hours 377–743 and contains 97,763 rows and 408 frauds. It uses different rows from the next 10% interval of the same seeded draws. Exact duplicates from the original working sample were excluded. The live demo deliberately includes extra high-risk examples from the evaluated holdout and medium-risk examples from validation to support demonstrations.

## Options compared

| Dataset | Labeled volume | Interpretability and computation | Access and relevance |
| --- | ---: | --- | --- |
| [PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) | 6,362,620 with 8,213 frauds | Transaction types and balances support the UI. Chunked reading and sampling keep RAM bounded. | Synthetic mobile money. Public anonymous download succeeded. CC BY-SA 4.0. |
| [ULB](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) | 284,807 with 492 frauds | Compact, mostly anonymous PCA columns. Amount and elapsed time can be explained directly. | Real European card data over two days. Kaggle metadata lists Open Database and Database Contents licenses. |
| [IEEE-CIS](https://www.kaggle.com/competitions/ieee-fraud-detection/data) | 590,540 training rows with about 20.7K frauds | Wide and partially anonymized transaction/identity tables require more RAM and a less intuitive entry form. | Real e-commerce benchmark. Competition access and use rules apply. |
| [BankSim](https://www.kaggle.com/datasets/ealaxi/banksim1) | 594,643 with 7,200 frauds | Manageable. Interpretable categories, demographics and amounts, with no opening balance fields. | Synthetic bank payments. CC BY-NC-SA 4.0 per Kaggle dataset metadata. |

The high holdout scores reflect separable simulator behavior. In particular, the relationship between amounts and opening balances may expose the synthetic fraud generator’s tendency to drain a balance. Closing balances, label fields, IDs and the built-in fraud flag are excluded from scoring.
