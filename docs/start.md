# Guided first session

Start from the project root. Double-click run.cmd on the prepared Windows computer. Leave its console running. For a fresh clone follow the README. Set Simulation and clear filters before comparing with a checkpoint.

## First 20 minutes

1. Open Executive Overview. Explain why user conversion uses 4,000 people rather than 11,447 sessions. Open Conversion Funnel and divide purchase sessions by all sessions. The answer differs from user conversion because the same person can visit repeatedly.
2. Switch to User Engagement. Filter Mobile then one country. Download both reports. Check the row count against Sessions. Clear both filters. On Retention compare an incomplete cell with a mature one. Explain why missing does not mean churn.
3. Select UCI. Compare repeat purchasing with simulated conversion. Write one sentence explaining why these are different questions. Use the real figures in a portfolio introduction and label simulation explicitly.
4. Open the notebook in a Jupyter-capable editor and select the project Python environment. Run from the top. Inspect a single sid before and after grouping. Change the outlier multiplier in a copy and count how many orders change flag.

## Reproduce a result

Run .venv\Scripts\python in PowerShell, then enter the following.

    import sqlite3
    db = sqlite3.connect('data/product.db')
    print(db.execute('select count(*),count(distinct uid),sum(amount) from orders_real').fetchone())
    print(db.execute('select count(distinct uid) from demo where amount>0').fetchone())

Use the query file to compare buyer concentration and repeat. Practice writing one query without looking at its solution. For a five-minute demo, begin with the data grain, show the two matching totals, explain one funnel exit, and finish with a test proposal and its limitations.

## Next week

Spend one session on SQL windows, one on Excel and Power Query, one on Power BI or Tableau and one on experiment interpretation. Then explain ml/results.txt without reading the script. Study cloud and orchestration only after reproducing the local pipeline. Cover interview questions 1–25 first and record your own 90-second explanation before reading the example.
