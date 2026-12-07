
-- 13 months, Nov 2025 - Nov 2026: handraisers per channel (handover campaign) and segment.
select
    month,
    case campaign
        when 'n8n Talk to Sales Web Form' then 'Talk to Sales form'
        when 'n8n license@n8n.io inbound email' then 'license@ inbox'
        when 'n8n sales@n8n.io inbound email' then 'sales@ inbox'
        else 'Other campaigns'
    end as channel,
    count(*) as total,
    countif(segment = 'ENT') as ent,
    countif(segment = 'MM') as mm,
    countif(segment = 'SMB') as smb
from people
where month >= date '2025-11-01'
group by 1, 2
order by 1, 2
