CREATE TABLE lab.fact_events
PARTITION BY DATE(ts)
CLUSTER BY sid AS SELECT eid,sid,ts,action FROM lab.stage_events;
SELECT action,COUNT(DISTINCT sid) AS visits FROM lab.fact_events
WHERE ts>=DATETIME '2025-02-01 00:00:00' AND ts<DATETIME '2025-03-01 00:00:00'
AND STARTS_WITH(sid,'S') GROUP BY action;
