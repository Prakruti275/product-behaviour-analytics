# Interview practice

**1. What is the product decision?**  
Decide which journey step merits a controlled improvement test and which buyers merit reorder research.

**2. Why two datasets?**  
Invoices support real repeat purchasing. Simulation supplies otherwise unobserved browsing and random assignment.

**3. What is the event grain?**  
One action at one time within a visit. Each real invoice is a single purchase action.

**4. Can we claim real conversion?**  
No. We cannot count visitors who never purchased.

**5. Why sample by customer?**  
Sampling lines would break invoice totals and repeat histories.

**6. What is selection bias here?**  
Anonymous buyers disappear and numeric ID patterns could correlate with acquisition.

**7. How does dropping duplicates affect sales?**  
It removes exact repeats but could discard legitimate identical scans.

**8. Why retain wholesale outliers?**  
Large accounts are part of observed demand. Show concentration alongside averages.

**9. What does gross mean?**  
Positive priced units times unit price before returns and costs.

**10. What is right censoring?**  
A user entering late may have insufficient time to return before observation ends.

**11. Why use rolling MAU?**  
A fixed 30-day lookback avoids changing month lengths.

**12. Why can DAU rise while stickiness falls?**  
The trailing monthly audience can grow faster than daily activity.

**13. Can weekly users equal summed daily users?**  
Only when no one returns across days in that week.

**14. What does a zero-second visit imply?**  
A single observed timestamp tells us nothing about dwell after that action.

**15. How do you identify a session without IDs?**  
Sort within user, flag the first event and gaps over a chosen timeout, then cumulatively sum flags.

**16. Why count adoption by user?**  
Heavy repeat usage should not increase reach.

**17. Which funnel problem comes first?**  
Compare absolute lost visits and downstream value alongside proportional loss and effort.

**18. Why order events?**  
A purchase from an earlier visit must not complete a later cart.

**19. Why might buyers appear to churn?**  
Seasonality, gifts and long replenishment cycles can produce inactivity.

**20. Which channel wins?**  
Specify conversion, volume or margin first. Cost data is required for return on spend.

**21. Why segment customers?**  
A one-time buyer and a frequent wholesaler need different follow-up and measurement.

**22. What is a cohort?**  
Users sharing an entry period whose later behaviour is aligned by elapsed time.

**23. Can retention rise after week two?**  
Yes. Exact-week activity allows skipped weeks.

**24. What is the difference between repeat and retention?**  
Repeat ignores when a second visit happens. Retention requires activity in a specific later window.

**25. How would you investigate exits?**  
Instrument errors, examine latency by device, interview users and test a targeted change.

**26. Why use Pandas?**  
Named columns and grouped transformations make event summaries auditable.

**27. What does NumPy add?**  
Vectorized arithmetic and a seeded generator support reproducible simulations.

**28. When should missing data stay blank?**  
Incomplete follow-up is unknown. Zero would falsely imply nobody returned.

**29. Why parse dates first?**  
Calendar windows and differences require time-aware arithmetic.

**30. How do you check a merge?**  
Declare expected cardinality and reconcile counts and monetary sums.

**31. What does a primary key ensure?**  
It uniquely identifies a row and prevents duplicate identifiers.

**32. What does a foreign key prevent?**  
It prevents child references to nonexistent parents when enforced.

**33. Why use LEFT JOIN for purchases?**  
Nonbuyers must stay in the denominator.

**34. WHERE or HAVING?**  
WHERE filters input rows. HAVING filters aggregated groups.

**35. What is a CTE?**  
A named intermediate query such as per-user order counts.

**36. How does a window differ from grouping?**  
A window adds a calculation while retaining individual rows.

**37. Why index uid and time?**  
It supports user history lookups with ordered timestamps.

**38. What is fan-out?**  
Joining visits to many actions repeats visit-level amounts.

**39. How does a view help?**  
It centralizes the source filter and join logic for reuse.

**40. Why stage a new SQLite database?**  
A failed rebuild should leave the prior database intact.

**41. Mean or median duration?**  
The median describes a typical visit more robustly when a few are very long.

**42. What is sample variance?**  
The sum of squared deviations from the mean divided by n minus one.

**43. Why report standard deviation?**  
Its units match the original measurement.

**44. Which distribution fits one purchase flag?**  
Bernoulli. Independent equal-probability flags sum to a binomial count.

**45. Why randomize by user?**  
One person should see a consistent checkout and contribute one independent primary outcome.

**46. What is the null hypothesis?**  
First-visit conversion probabilities are equal for A and B.

**47. What does a p-value measure?**  
Under the null and test assumptions it measures the probability of a result at least as extreme.

**48. Why use Wilson intervals?**  
Simple normal intervals can behave poorly for small counts or extreme rates.

**49. What does a 95% interval mean?**  
Under repeated valid sampling the procedure covers the target about 95% of the time.

**50. Why use Fisher for sparse data?**  
Its conditional calculation avoids reliance on large expected cell counts.

**51. What does chi-square test here?**  
Independence between assigned arm and purchase outcome.

**52. Why Welch's t-test?**  
It compares independent means without requiring equal group variances.

**53. Why distinguish points and percent?**  
Moving from 10% to 12% is two points and 20% relative lift.

**54. When should you avoid launching a significant result?**  
When lift is too small, guardrails fail or assignment and instrumentation are suspect.

**55. What is statistical power?**  
The probability of detecting a specified effect if it exists under the design.

**56. Why does repeated peeking hurt?**  
Many unplanned chances to stop inflate false positives.

**57. Why logistic regression?**  
A logistic link maps linear predictors to probabilities for a binary label.

**58. Does correlation identify causes?**  
No. Confounding or shared measurement can explain an association.

**59. What is leakage in this project?**  
Using all-time frequency to predict returns after March 30 reveals future behaviour.

**60. Why standardize before K-Means?**  
Euclidean distance would otherwise emphasize variables with larger numeric scales.

**61. What is validation for?**  
It compares choices on training folds while preserving an untouched evaluation set.

**62. Why report average precision?**  
It summarizes precision across recall levels and can be compared to outcome prevalence.

**63. Why use Plotly?**  
Hover details and zoom let reviewers investigate unusual dates without extra reports.

**64. What should Streamlit cache?**  
Cache source reads keyed by file version. Apply current selections after loading.

**65. Why separate dbt and Airflow?**  
dbt expresses data transformations while Airflow coordinates when tasks run and retry.

**66. What is a pivot table?**  
A grouped calculation that changes shape as fields move between rows, columns and values.

**67. Why use Power Query?**  
Recorded import and cleanup steps can run again at refresh.

**68. What is DAX filter context?**  
The set of rows selected by slicers, relationships and visual groups when evaluating a measure.

**69. Why use Tableau FIXED?**  
It computes at declared dimensions even when the visible chart has more detail.

**70. What is partition pruning?**  
Restricting reads to date partitions that can satisfy a filter.

**71. Why use BigQuery?**  
Serverless SQL can scan shared analytical tables without managing a local database server.

**72. Why separate Snowflake warehouses?**  
Different compute pools can isolate loading workloads from dashboard traffic.

**73. What does Redshift distribution affect?**  
Row placement changes how much data workers must exchange for joins.

**74. Why avoid collecting a Spark dataset?**  
Moving every row to the driver can exhaust its memory.

**75. What does Databricks add?**  
A managed workspace for notebooks, compute and governed data tables.

**76. Why keep a notebook?**  
It pairs executable calculations with assumptions and visible intermediate checks.

**77. Why use SQLite before PostgreSQL or MySQL?**  
A portable file supports local study while servers support concurrent clients and access control.

**78. When would Sheets be useful?**  
A small shared KPI summary lets collaborators review formulas and comment on exceptions.

**79. What is Seaborn adding to Matplotlib?**  
Statistical plotting defaults and labelled heatmaps on Matplotlib axes.

**80. What does Statsmodels add to SciPy?**  
Model summaries and coefficient inference complement SciPy distribution and test functions.
