-- One simulated session per row. The event count is valid as a depth
-- because build.py verifies that each path is an ordered funnel prefix.
WITH steps AS (
 SELECT sid, COUNT(*) AS depth FROM events GROUP BY sid
), visits AS (
 SELECT d.sid,d.uid,DATE(d.ts) AS day,d.country,d.device,d.platform,d.channel,
        d.segment,d.arm,CAST(d.seconds AS INTEGER) AS seconds,d.amount,
        CASE WHEN d.amount>0 THEN 1 ELSE 0 END AS buyer,steps.depth,
        MIN(DATE(d.ts)) OVER (PARTITION BY uid) AS first_day
 FROM demo d JOIN steps ON steps.sid=d.sid
), weeks AS (
 SELECT *,DATE(day,'-6 days','weekday 1') AS week_start,
 DATE(first_day,'-6 days','weekday 1') AS cohort FROM visits
)
SELECT *,CAST((julianday(week_start)-julianday(cohort))/7 AS INTEGER) AS age
FROM weeks ORDER BY day,sid;

-- One observed invoice per row. The first seven characters are the month.
SELECT sid AS invoice, uid AS customer, DATE(ts) AS order_day,
       SUBSTR(ts,1,7) AS order_month,country AS market,amount AS gross,segment AS frequency_band
FROM orders_real ORDER BY ts,sid;
