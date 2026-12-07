
-- Monthly unique handraisers by customer region, total and ENT+MM.
select
    month,
    countif(region = 'AMER') as amer,
    countif(region = 'LATAM') as latam,
    countif(region = 'EMEA') as emea,
    countif(region = 'APAC') as apac,
    countif(region = 'Unknown') as unknown_region,
    countif(region = 'AMER' and segment = 'ENT') as amer_ent,
    countif(region = 'LATAM' and segment = 'ENT') as latam_ent,
    countif(region = 'EMEA' and segment = 'ENT') as emea_ent,
    countif(region = 'APAC' and segment = 'ENT') as apac_ent,
    countif(region = 'Unknown' and segment = 'ENT') as unknown_ent,
    countif(region = 'AMER' and segment = 'MM') as amer_mm,
    countif(region = 'LATAM' and segment = 'MM') as latam_mm,
    countif(region = 'EMEA' and segment = 'MM') as emea_mm,
    countif(region = 'APAC' and segment = 'MM') as apac_mm,
    countif(region = 'Unknown' and segment = 'MM') as unknown_mm,
    countif(region = 'AMER' and segment = 'SMB') as amer_smb,
    countif(region = 'LATAM' and segment = 'SMB') as latam_smb,
    countif(region = 'EMEA' and segment = 'SMB') as emea_smb,
    countif(region = 'APAC' and segment = 'SMB') as apac_smb,
    countif(region = 'Unknown' and segment = 'SMB') as unknown_smb
from people
group by month
order by month
