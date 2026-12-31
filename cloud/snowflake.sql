CREATE TEMPORARY TABLE stage_events(eid NUMBER,sid VARCHAR,ts TIMESTAMP_NTZ,action VARCHAR);
PUT file:///path/to/events.csv @%stage_events;
COPY INTO stage_events FROM @%stage_events FILE_FORMAT=(TYPE=CSV SKIP_HEADER=1 FIELD_OPTIONALLY_ENCLOSED_BY='"');
CREATE TEMPORARY TABLE fact_events AS SELECT * FROM stage_events ORDER BY ts;
SELECT action,COUNT(DISTINCT sid) AS visits FROM fact_events
WHERE ts>='2025-02-01' AND ts<'2025-03-01' AND sid LIKE 'S%' GROUP BY action;
