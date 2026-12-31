CREATE TEMP TABLE fact_events(eid BIGINT,sid VARCHAR(50),ts TIMESTAMP,action VARCHAR(30))
DISTKEY(sid) SORTKEY(ts);
COPY fact_events FROM 's3://your-approved-bucket/events.csv'
IAM_ROLE default CSV IGNOREHEADER 1 TIMEFORMAT 'auto';
SELECT action,COUNT(DISTINCT sid) AS visits FROM fact_events
WHERE ts>='2025-02-01' AND ts<'2025-03-01' AND sid LIKE 'S%' GROUP BY action;
