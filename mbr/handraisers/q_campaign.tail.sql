
-- Monthly unique emails per campaign (a person in two campaigns counts in both rows),
-- with segment taken from that person's latest membership in the month.
, per_campaign as (
    select distinct c.month, c.campaign_label, c.email, p.segment
    from clean as c
    inner join people as p using (month, email)
)
select
    month,
    campaign_label,
    count(*) as total,
    countif(segment = 'ENT') as ent,
    countif(segment = 'MM') as mm,
    countif(segment = 'SMB') as smb,
    countif(segment = 'Unknown') as unknown_segment
from per_campaign
where month >= date '2026-09-01'
group by month, campaign_label
order by month, campaign_label
