-- 1. Inspect ten simulated visits
SELECT * FROM demo LIMIT 10;

-- 2. Find long visits using seconds
SELECT sid,seconds FROM demo WHERE seconds>600 ORDER BY seconds DESC;

-- 3. List observed markets without repeats
SELECT DISTINCT country FROM orders_real ORDER BY country;

-- 4. Count unique buyers
SELECT COUNT(DISTINCT uid) FROM orders_real;

-- 5. Measure gross positive sales
SELECT ROUND(SUM(amount),2) FROM orders_real;

-- 6. Compare mean and extreme baskets
SELECT AVG(amount),MIN(amount),MAX(amount) FROM orders_real;

-- 7. Group buyers by country
SELECT country,COUNT(DISTINCT uid) buyers FROM orders_real GROUP BY country ORDER BY buyers DESC;

-- 8. Keep markets with ten or more orders
SELECT country,COUNT(*) FROM orders_real GROUP BY country HAVING COUNT(*)>=10;

-- 9. Attach user provenance to visits
SELECT s.sid,u.source_name FROM sessions s INNER JOIN users u ON s.uid=u.uid LIMIT 20;

-- 10. Preserve events without a purchase
SELECT e.eid,COALESCE(c.amount,0) FROM events e LEFT JOIN conversions c ON c.eid=e.eid LIMIT 20;

-- 11. Classify order sizes in GBP
SELECT CASE WHEN amount>=500 THEN 'large' ELSE 'small' END tier,COUNT(*) FROM orders_real GROUP BY 1;

-- 12. Find orders above the overall average
SELECT * FROM orders_real WHERE amount>(SELECT AVG(amount) FROM orders_real);

-- 13. Find users who never purchased in simulation
SELECT DISTINCT uid FROM demo a WHERE NOT EXISTS (SELECT 1 FROM demo b WHERE a.uid=b.uid AND b.amount>0);

-- 14. Compute purchase share per channel by user
SELECT channel,1.0*COUNT(DISTINCT CASE WHEN amount>0 THEN uid END)/COUNT(DISTINCT uid) FROM demo GROUP BY channel;

-- 15. Daily active users by visit start
SELECT DATE(ts) d,COUNT(DISTINCT uid) dau FROM demo GROUP BY DATE(ts) ORDER BY d;

-- 16. Count visits by hour in SQLite
SELECT strftime('%H',ts),COUNT(*) FROM demo GROUP BY 1;

-- 17. Find first observed orders
SELECT uid,MIN(ts) FROM orders_real GROUP BY uid;

-- 18. Sequence visits with a stable tie breaker
SELECT uid,sid,ROW_NUMBER() OVER(PARTITION BY uid ORDER BY ts,sid) visit_no FROM demo;

-- 19. Show the previous invoice time
SELECT uid,ts,LAG(ts) OVER(PARTITION BY uid ORDER BY ts,sid) previous_ts FROM orders_real;

-- 20. Compute time until next visit in days
SELECT uid,julianday(LEAD(ts) OVER(PARTITION BY uid ORDER BY ts))-julianday(ts) gap FROM demo;

-- 21. Rank buyers by total spend
WITH totals AS (SELECT uid,SUM(amount) spend FROM orders_real GROUP BY uid) SELECT uid,spend,DENSE_RANK() OVER(ORDER BY spend DESC) position_no FROM totals;

-- 22. Divide customers into spend quartiles
SELECT uid,NTILE(4) OVER(ORDER BY SUM(amount),uid) quartile FROM orders_real GROUP BY uid;

-- 23. Accumulate sales in invoice order
SELECT ts,SUM(amount) OVER(ORDER BY ts,sid ROWS UNBOUNDED PRECEDING) cumulative FROM orders_real;

-- 24. Smooth daily users over seven observed days
WITH d AS (SELECT DATE(ts) dt,COUNT(DISTINCT uid) n FROM demo GROUP BY 1) SELECT dt,AVG(n) OVER(ORDER BY dt ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) FROM d;

-- 25. Calculate daily growth versus prior observed date
WITH d AS (SELECT DATE(ts) dt,COUNT(DISTINCT uid) n FROM demo GROUP BY 1) SELECT dt,1.0*n/LAG(n) OVER(ORDER BY dt)-1 growth FROM d;

-- 26. Count active users in final seven days
SELECT COUNT(DISTINCT uid) FROM demo WHERE DATE(ts)>=date((SELECT MAX(ts) FROM demo),'-6 days');

-- 27. Compute trailing thirty day active users
SELECT COUNT(DISTINCT uid) FROM demo WHERE DATE(ts)>=date((SELECT MAX(ts) FROM demo),'-29 days');

-- 28. Calculate mean visit duration per system
SELECT platform,AVG(seconds) FROM demo GROUP BY platform;

-- 29. Measure visits per user
SELECT 1.0*COUNT(*)/COUNT(DISTINCT uid) FROM demo;

-- 30. Compare buyer frequency segments
SELECT segment,COUNT(DISTINCT uid),SUM(amount) FROM orders_real GROUP BY segment;

-- 31. Compute repeat buyer rate using a CTE
WITH f AS (SELECT uid,COUNT(*) n FROM orders_real GROUP BY uid) SELECT AVG(CASE WHEN n>1 THEN 1.0 ELSE 0 END) FROM f;

-- 32. Calculate gross sales per observed buyer
SELECT SUM(amount)/COUNT(DISTINCT uid) FROM orders_real;

-- 33. Count validated funnel sessions by stage
SELECT action,COUNT(DISTINCT e.sid) n FROM events e JOIN demo d ON d.sid=e.sid GROUP BY action ORDER BY n DESC;

-- 34. Measure cart abandonment before checkout
WITH f AS (SELECT sid,MAX(CASE WHEN action='checkout' THEN 1 ELSE 0 END) ok FROM events GROUP BY sid HAVING MAX(CASE WHEN action='cart' THEN 1 ELSE 0 END)=1) SELECT 1-AVG(1.0*ok) FROM f;

-- 35. Measure reach by feature
SELECT action,1.0*COUNT(DISTINCT uid)/(SELECT COUNT(DISTINCT uid) FROM demo) FROM events e JOIN demo d ON e.sid=d.sid GROUP BY action;

-- 36. Count consecutive journey transitions
WITH j AS (SELECT action,LEAD(action) OVER(PARTITION BY sid ORDER BY ts,eid) following FROM events) SELECT action,following,COUNT(*) FROM j WHERE following IS NOT NULL GROUP BY action,following;

-- 37. Compare first visit conversion by experimental arm
WITH f AS (SELECT arm,amount,ROW_NUMBER() OVER(PARTITION BY uid ORDER BY ts) rn FROM demo) SELECT arm,AVG(CASE WHEN amount>0 THEN 1.0 ELSE 0 END) FROM f WHERE rn=1 GROUP BY arm;

-- 38. Group buyers by first observed month
WITH f AS (SELECT uid,MIN(ts) t FROM orders_real GROUP BY uid) SELECT strftime('%Y-%m',t),COUNT(*) FROM f GROUP BY 1;

-- 39. Measure next calendar month return for mature cohorts
WITH f AS (SELECT uid,date(MIN(ts),'start of month') m FROM orders_real GROUP BY uid) SELECT m,1.0*COUNT(DISTINCT o.uid)/COUNT(DISTINCT f.uid) retention FROM f LEFT JOIN orders_real o ON o.uid=f.uid AND date(o.ts,'start of month')=date(m,'+1 month') WHERE date(m,'+2 months')<=(SELECT MAX(ts) FROM orders_real) GROUP BY m;

-- 40. Measure last two 28 day windows of inactivity
WITH ref AS (SELECT date(MAX(ts)) d FROM demo), p AS (SELECT DISTINCT uid FROM demo,ref WHERE date(ts) BETWEEN date(d,'-55 days') AND date(d,'-28 days')), c AS (SELECT DISTINCT uid FROM demo,ref WHERE date(ts)>date(d,'-28 days')) SELECT 1-1.0*COUNT(c.uid)/COUNT(*) FROM p LEFT JOIN c ON p.uid=c.uid;

-- 41. Compute recency relative to the latest order
SELECT uid,julianday((SELECT MAX(ts) FROM orders_real))-julianday(MAX(ts)) days_ago FROM orders_real GROUP BY uid;

-- 42. Estimate top ten buyer concentration
WITH top_buyers AS (SELECT SUM(amount) total FROM orders_real GROUP BY uid ORDER BY total DESC LIMIT 10) SELECT SUM(total)/(SELECT SUM(amount) FROM orders_real) FROM top_buyers;

-- 43. Check for missing parent sessions
SELECT COUNT(*) FROM events e LEFT JOIN sessions s ON e.sid=s.sid WHERE s.sid IS NULL;

-- 44. Detect duplicated event grain
SELECT sid,ts,action,COUNT(*) FROM events GROUP BY sid,ts,action HAVING COUNT(*)>1;
