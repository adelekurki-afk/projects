select
    month,
    campaign,
    count(distinct person_id) as total,
    count(distinct if(segment = 'ENT', person_id, null)) as ent,
    count(distinct if(segment = 'MM', person_id, null)) as mm,
    count(distinct if(segment = 'SMB', person_id, null)) as smb,
    count(distinct if(segment = 'Unknown', person_id, null)) as unknown_segment
from people
where month >= date '2026-09-01'
group by month, campaign
order by month, total desc
