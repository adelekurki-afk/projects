
-- 13 months, Nov 2025 - Nov 2026: unique Paid LinkedIn lead-form people by segment.
-- Paid LinkedIn leads are not handed to sales, so they sit outside the handover count.
select
    c.month,
    count(distinct c.email) as total,
    count(distinct if(p.segment = 'ENT', c.email, null)) as ent,
    count(distinct if(p.segment = 'MM', c.email, null)) as mm,
    count(distinct if(p.segment = 'SMB', c.email, null)) as smb
from clean as c
inner join people as p using (month, email)
where c.campaign_label = 'Paid LinkedIn' and c.month >= date '2025-11-01'
group by 1
order by 1
