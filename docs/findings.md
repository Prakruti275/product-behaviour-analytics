# Decision brief

## Observed sales

Of 872 sampled buyers, 579 placed at least two qualifying orders (66.4%). The top ten buyers generated 28.5% of £1,599,081.24 in positive sales. Calculate concentration with query 42 and repeat with query 31. Monitor the largest accounts separately. Compare median reorder gaps by account size before setting reminder timing. Newer buyers have less time to reorder, so a more useful follow-up would compare equal 90-day horizons for mature first-order cohorts.

UK orders account for £1,317,242.30. Report other countries separately to prevent UK volume dominating comparisons. Sales alone cannot distinguish reach from conversion. Instrument product views, availability and checkout errors before attributing a market gap to UX.

## Simulated journeys

Of 11,447 sessions, 9,734 reached a product and 4,687 added an item. The 5,047 lost visits represent 51.8% of views. Inspect delivery costs and stock messaging in a real implementation. Test showing total cost earlier with user-level purchase as primary outcome and cancellations as a guardrail.

Email has 33.3% buyer conversion among 1,013 users versus 29.3% among 985 social users. Channel was assigned randomly with no programmed effect. This is a useful example of why a ranking alone should not trigger a spending change.

The standard checkout converted 258 of 1,980 first visits. The simplified version converted 280 of 2,020. The observed gain is about 0.83 percentage points. Review uncertainty in the notebook before proposing a decision. The checkout change affects only visitors who get that far, which dilutes all-visitor lift. Retain the randomized denominator.

The two-sided Fisher test gives p = 0.458. The Newcombe 95% interval runs from −1.29 to +2.95 percentage points. These data remain compatible with harm or improvement. Avoid recommending rollout on this result. Choose an economically meaningful minimum effect and size a new test before collecting more data.

The simulated user count falls near the end because the generator stops enrolling new users after day 84. Do not read that design choice as evidence of dissatisfaction.

## Model review

The four real buyer clusters have silhouette 0.345. The 137 buyers in the highest frequency cluster averaged about 12 orders. Treat these groups as exploratory. On 524 held-out simulated users, engagement ROC AUC was 0.798 and inactivity ROC AUC was 0.829. Recency produced the largest permutation importance for both labels. These scores describe one artificial environment. Validate on later real cohorts before considering outreach.
