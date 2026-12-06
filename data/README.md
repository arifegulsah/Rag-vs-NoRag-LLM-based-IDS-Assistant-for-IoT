# Data

## TON_IoT (not included)

The scripts use the **network** part of the TON_IoT dataset as a single CSV (`ton_iot.csv`: 211,043 rows,
44 columns, no `ts` column; classes in `type`). Download it from the official UNSW TON_IoT page
(research.unsw.edu.au/projects/toniot-datasets) and cite:

> N. Moustafa, "A new distributed architecture for evaluating AI-based security systems at the edge: Network TON_IoT
> datasets," Sustainable Cities and Society, 72, 102994, 2021.

Place it at `GNIoTS - PROJE/ton_iot.csv` on Google Drive (or `$TON_BASE/ton_iot.csv` locally).

| class | raw | after duplicate/contradiction removal | train | test |
|---|---:|---:|---:|---:|
| normal | 50,000 | 23,658 | 18,926 | 4,732 |
| injection | 20,000 | 19,722 | 15,778 | 3,944 |
| password | 20,000 | 15,245 | 12,196 | 3,049 |
| ddos | 20,000 | 11,869 | 9,495 | 2,374 |
| xss | 20,000 | 8,650 | 6,920 | 1,730 |
| dos | 20,000 | 6,432 | 5,146 | 1,286 |
| scanning | 20,000 | 4,476 | 3,581 | 895 |
| backdoor | 20,000 | 1,966 | 1,573 | 393 |
| mitm | 1,043 | 1,033 | 826 | 207 |
| ransomware | 20,000 | 248 | 198 | 50 |
| **total** | **211,043** | **93,299** | **74,639** | **18,660** |

## `secilmis_2ser_flowlar.csv`

The 20 evaluation flows: two test-set flows per class that the Random Forest classified correctly (seed 42),
produced by `src/02_select_flows.py`. Columns: all 44 original columns plus `orijinal_satir` (0-based row index in
`ton_iot.csv`), `csv_satir_no` (line number in the CSV file), `gercek` (true class), `tahmin` (predicted class),
`p_tahmin` (confidence) and `p_<class>` (class probabilities).

The model sees 33 of these columns. Not used by the model: `orijinal_satir`, `csv_satir_no`, `gercek`, `tahmin`,
`p_tahmin`, `src_ip`, `src_port`, `dst_ip`, `dst_port`, `dns_query`, `ssl_subject`, `ssl_issuer`, `http_uri`,
`http_user_agent`, `label`, `type` and the ten `p_<class>` columns.
