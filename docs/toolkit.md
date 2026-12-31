# Tool practice guide

Use docs/interview.md for oral questions and answers. For each row, predict the result, execute locally where available, then explain the mistake to avoid.

|Tool and purpose|Mechanism and first exercise|Mistake to avoid|
|---|---|---|
|Python runs repeatable scripts|Run python build.py and follow one function call from retail to sessions.|Running from the wrong directory changes relative paths.|
|Pandas organizes tabular data|In the notebook use s.groupby('country').uid.nunique() to measure reach.|Counting rows counts visits.|
|NumPy performs array math|Try np.percentile(s.seconds,[50,95]) and compare tails.|Percentiles use 0–100 while Pandas quantile uses 0–1.|
|Jupyter pairs code with explanations|Run study.py or open analysis.ipynb and restart then run all cells.|Hidden state from out-of-order cells can conceal dependencies.|
|SQL retrieves and aggregates rows|Run sql/practice.sql query 14 then substitute device for channel.|A distinct numerator needs a compatible denominator.|
|SQLite stores relational data in a file|Open sqlite3.connect('data/product.db') and inspect PRAGMA foreign_key_check.|Enable foreign keys on every writing connection.|
|PostgreSQL supports multiuser analytical SQL|Use psql and the COPY instructions in sql/README.md. Try EXPLAIN before a date filter.|Client and server file paths differ.|
|MySQL supports transactional applications and reporting|Use the mysql client, YEARWEEK and EXPLAIN as in the database lab.|An implicit join on a nonunique key can multiply rows.|
|SciPy supplies statistical distributions and tests|Compare stats.fisher_exact with stats.chi2_contingency on user counts.|A session is not an independent assignment.|
|Statsmodels estimates uncertainty and regression|Add country to the logit formula. Compare odds ratios and intervals.|Odds ratios do not equal changes in probability.|
|Matplotlib controls figures and axes|Change the subplot layout in study.py and rerun.|A shared scale can compress a different unit.|
|Seaborn maps DataFrames to statistical charts|Try sns.histplot(s,x='seconds',hue='device') and normalize within device.|Raw counts favour the bigger group.|
|Plotly enables browser interactions|Add hover_data=['users'] to a channel bar chart using the grouped table.|Do not include personal identifiers in public tooltips.|
|Streamlit reruns Python after widget changes|Use streamlit run app/dashboard.py then combine device and date.|Caching a filtered table without its filter keys returns stale results.|
|Scikit-learn fits pipelines|Run python ml/train.py and compare AP to prevalence.|Fit preprocessing inside training folds.|
|Excel and Sheets expose formulas to reviewers|Try SUMIFS and QUERY in excel/README.md. Check both against SQLite.|Mixed dates and text can silently omit rows.|
|Power Query records refreshable transforms|Replay deduplication before grouping line amounts.|Dropping columns first can collapse distinct records.|
|Power BI and DAX compute filtered measures|Use DISTINCTCOUNT and DIVIDE in powerbi/measures.dax and test one channel.|Calculated columns are fixed at refresh.|
|Tableau creates interactive visual groupings|Try the FIXED expression and minimum user parameter in tableau/README.md.|Ordinary filters may leave a FIXED denominator unchanged.|
|BigQuery scans columnar storage|Review PARTITION BY in cloud/bigquery.sql and estimate bytes.|LIMIT alone need not reduce data scanned.|
|Snowflake isolates compute|Trace PUT then COPY in cloud/snowflake.sql.|Idle compute may cost money.|
|Redshift distributes joins|Review DISTKEY and SORTKEY in cloud/redshift.sql.|An uneven key can overload a worker.|
|dbt compiles model SQL|Run dbt build in the optional lab and inspect compiled ref output.|A model reference uses the model name without extension.|
|Airflow schedules dependencies|Read load >> check and try the dated test in etl/README.md.|Retries require repeatable writes.|
|PySpark processes partitions|Inspect groupBy and explain in spark_lab.py.|Avoid collecting the entire dataset.|
|Databricks runs shared notebooks|Register a temp view in the optional volume exercise.|Session-local views are not durable tables.|

## Interview script

“I built a local analytics platform to answer two questions. Which buyers reorder, and where could a product team investigate conversion loss? I sampled complete customer histories from UCI Online Retail. After cleaning, I reconciled 3,416 orders from 872 buyers in Python and SQLite. About two thirds ordered more than once, but buyers entering late had less time to return. I would compare equal follow-up windows before targeting reminders.

Invoices cannot tell me who browsed and left, so I built a separate simulated event log. I checked event ordering, calculated cohort retention and compared two checkout versions by randomized user. The largest simulated loss was between product view and cart. I would instrument delivery-cost visibility and test it with a purchase metric and a cancellation guardrail. The dashboard lets reviewers reproduce the results and export the filtered records.”

## Resume bullet

Built a Python, SQLite and Streamlit analytics platform for 3,416 observed retail orders and a separate 30,925-event simulation. Implemented 44 SQL analyses, cohort and funnel reporting, randomized checkout analysis and Excel exports.

Do not describe the simulation as a live deployment, claim measured business impact or list software tutorials as production experience.
