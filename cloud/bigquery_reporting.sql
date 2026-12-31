-- GoogleSQL. Run in a project containing a dataset called lab.
-- Load the six normalized CSVs into lab as named tables before running.
CREATE OR REPLACE VIEW lab.order_amounts AS
SELECT e.sid, SUM(CAST(c.amount AS NUMERIC)) AS gross
FROM lab.events e JOIN lab.conversions c ON e.eid=c.eid
GROUP BY e.sid;

CREATE OR REPLACE VIEW lab.Orders_BI AS
SELECT s.sid AS invoice,s.uid AS customer,DATE(s.ts) AS order_day,
       FORMAT_DATE('%Y-%m', DATE(s.ts)) AS order_month,s.country AS market,
       a.gross,s.segment AS frequency_band
FROM lab.sessions s
JOIN lab.users u ON u.uid=s.uid
JOIN lab.order_amounts a ON a.sid=s.sid
WHERE u.source_name='UCI';

CREATE OR REPLACE VIEW lab.Visits_BI AS
WITH depth_per_session AS (
  SELECT sid,COUNT(*) AS depth FROM lab.events GROUP BY sid
), visits AS (
  SELECT s.sid,s.uid,DATE(s.ts) AS day,s.country,d.device,d.platform,c.channel,
         s.segment,s.arm,CAST(s.seconds AS INT64) AS seconds,
         COALESCE(a.gross,0) AS amount,IF(a.gross>0,1,0) AS buyer,p.depth,
         MIN(DATE(s.ts)) OVER(PARTITION BY s.uid) AS first_day
  FROM lab.sessions s
  JOIN lab.users u ON s.uid=u.uid
  JOIN lab.devices d ON d.did=s.did
  JOIN lab.channels c ON s.cid=c.cid
  JOIN depth_per_session p ON s.sid=p.sid
  LEFT JOIN lab.order_amounts a ON s.sid=a.sid
  WHERE u.source_name='Simulation'
)
SELECT *,DATE_TRUNC(day,WEEK(MONDAY)) AS week_start,
       DATE_TRUNC(first_day,WEEK(MONDAY)) AS cohort,
       DATE_DIFF(day,first_day,WEEK(MONDAY)) AS age
FROM visits;

CREATE OR REPLACE VIEW lab.Journey_BI AS
SELECT e.sid,v.uid,
 CASE e.action WHEN 'visit' THEN '1  Visit' WHEN 'view' THEN '2  View'
 WHEN 'cart' THEN '3  Cart' WHEN 'checkout' THEN '4  Checkout'
 WHEN 'purchase' THEN '5  Purchase' END AS stage,
 ROW_NUMBER() OVER(PARTITION BY e.sid ORDER BY e.ts,e.eid) AS step
FROM lab.events e JOIN lab.Visits_BI v ON e.sid=v.sid;

-- Real sales and repeat buyers.
WITH buyers AS (
 SELECT customer,COUNT(*) AS invoices,SUM(gross) AS sales FROM lab.Orders_BI GROUP BY customer
)
SELECT COUNT(*) AS buyers,SUM(invoices) AS orders,SUM(sales) AS gross,
 SAFE_DIVIDE(COUNTIF(invoices>1),COUNT(*)) AS repeat_rate FROM buyers;

-- User conversion by acquisition channel.
SELECT channel,COUNT(DISTINCT uid) AS users,
 SAFE_DIVIDE(COUNT(DISTINCT IF(buyer=1,uid,NULL)),COUNT(DISTINCT uid)) AS conversion
FROM lab.Visits_BI GROUP BY channel ORDER BY conversion DESC;

-- Absolute reach and subsequent loss.
WITH stages AS (
 SELECT stage,COUNT(DISTINCT sid) AS sessions FROM lab.Journey_BI GROUP BY stage
)
SELECT stage,sessions,1-SAFE_DIVIDE(LEAD(sessions) OVER(ORDER BY stage),sessions) AS loss
FROM stages ORDER BY stage;

-- Return share within each fully observed cohort week.
WITH observed AS (
 SELECT cohort,age,COUNT(DISTINCT uid) AS returning_users FROM lab.Visits_BI GROUP BY cohort,age
), sizes AS (
 SELECT cohort,COUNT(DISTINCT uid) AS members FROM lab.Visits_BI GROUP BY cohort
)
SELECT s.cohort,age_index AS age,SAFE_DIVIDE(COALESCE(o.returning_users,0),s.members) AS retention
FROM sizes s CROSS JOIN UNNEST(GENERATE_ARRAY(0,15)) AS age_index
LEFT JOIN observed o ON o.cohort=s.cohort AND o.age=age_index
WHERE DATE_ADD(s.cohort,INTERVAL (7*age_index+6) DAY)<=(SELECT MAX(day) FROM lab.Visits_BI)
ORDER BY s.cohort,age;
