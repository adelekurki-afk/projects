
-- Monthly unique handraisers by segment: incl. Paid LinkedIn (MBR headline) and organic only.
select
    month,
    count(*) as total,
    countif(segment = 'ENT') as ent,
    countif(segment = 'MM') as mm,
    countif(segment = 'SMB') as smb,
    countif(segment = 'Unknown') as unknown_segment,
    countif(is_organic) as organic_total,
    countif(is_organic and segment = 'ENT') as organic_ent,
    countif(is_organic and segment = 'MM') as organic_mm,
    countif(is_organic and segment = 'SMB') as organic_smb,
    countif(is_linkedin) as linkedin_total,
    countif(is_linkedin and segment = 'ENT') as linkedin_ent,
    countif(is_linkedin and segment = 'MM') as linkedin_mm,
    countif(is_linkedin and segment = 'SMB') as linkedin_smb
from people
group by month
order by month
