select
    month,
    count(distinct person_id) as total,
    count(distinct if(segment = 'ENT', person_id, null)) as ent,
    count(distinct if(segment = 'MM', person_id, null)) as mm,
    count(distinct if(segment = 'SMB', person_id, null)) as smb,
    count(distinct if(segment = 'Unknown', person_id, null)) as unknown_segment,
    countif(is_google_mismatch) as google_account_fix
from people
group by month
order by month
