select cast(ts as date) as event_date, count(distinct sid) as visits
from {{ ref('events') }}
where sid like 'S%'
group by 1
