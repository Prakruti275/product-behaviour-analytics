select * from {{ ref('daily') }} where visits < 1 or event_date is null
