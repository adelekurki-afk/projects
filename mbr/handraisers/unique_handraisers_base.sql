-- Unique handraisers for the Marketing MBR (campaign-member definition).
-- One row per (month, email): distinct lower(email) among members of the six
-- handraiser campaigns whose CampaignMember.CreatedDate (UTC date) is in the month.
-- Same population as the October 2026 MBR table (2,136 = 226 / 422 / 1,488 on the 10 Nov pull).
-- Free-mail included; @n8n.io and @test* emails excluded.
-- Segment: Lead.Sales_Segment__c, else CampaignMember.Sales_Segment__c (contacts).
-- Geo: dim_crm_person.reporting_region (customer geography), else Lead.Reporting_Region__c.
-- A person in several campaigns in a month counts once in totals; segment and geo
-- come from their latest membership that month.
-- Window: 18 months, Jun 2025 - Nov 2026. Edit the two dates to move it.
-- This file holds only the CTEs; run it with one of the q_*.tail.sql files appended:
--   cat unique_handraisers_base.sql q_segment.tail.sql
-- data/*.csv are those outputs; make_charts.py turns them into charts/.

with campaigns as (
    select campaign_name, campaign_label, bucket
    from unnest([
        struct('n8n Talk to Sales Web Form' as campaign_name, 'Talk to Sales form' as campaign_label, 'organic' as bucket),
        struct('n8n license@n8n.io inbound email', 'license@ inbox', 'organic'),
        struct('n8n sales@n8n.io inbound email', 'sales@ inbox', 'organic'),
        struct('Business Plan Inquiry Web Form', 'Business Plan form', 'organic'),
        struct('n8n Business Plan Inquiry Web Form', 'Business Plan form', 'organic'),
        struct('n8n Embed Contact Us Form', 'Embed contact form', 'organic'),
        struct('Paid SoMe - Contact n8n - Global', 'Paid LinkedIn', 'linkedin'),
        struct('Paid Some - Contact n8n - Global', 'Paid LinkedIn', 'linkedin'),
        struct('Paid SoMe - Contact n8n', 'Paid LinkedIn', 'linkedin'),
        struct('Paid Some - Contact n8n', 'Paid LinkedIn', 'linkedin')
    ])
),

members as (
    select
        date_trunc(date(cm.CreatedDate), month) as month,
        cm.CreatedDate as member_created_at,
        camp.campaign_label,
        camp.bucket,
        lower(trim(coalesce(l.Email, ct.Email, cm.Email))) as email,
        case
            when upper(coalesce(l.Sales_Segment__c, cm.Sales_Segment__c, '')) in ('ENT', 'ENTERPRISE') then 'ENT'
            when upper(coalesce(l.Sales_Segment__c, cm.Sales_Segment__c, '')) in ('MM', 'MID-MARKET', 'MID MARKET', 'MIDMARKET') then 'MM'
            when upper(coalesce(l.Sales_Segment__c, cm.Sales_Segment__c, '')) = 'SMB' then 'SMB'
            else 'Unknown'
        end as segment,
        case
            when coalesce(pc.reporting_region, pl.reporting_region, l.Reporting_Region__c) in ('AMER', 'EMEA', 'APAC', 'LATAM')
                then coalesce(pc.reporting_region, pl.reporting_region, l.Reporting_Region__c)
            else 'Unknown'
        end as region
    from `n8n-telemetry.salesforce_bq.CampaignMember` as cm
    inner join `n8n-telemetry.salesforce_bq.Campaign` as c
        on c.Id = cm.CampaignId
    inner join campaigns as camp
        on camp.campaign_name = c.Name
    left join `n8n-telemetry.salesforce_bq.Lead` as l
        on l.Id = cm.LeadId and not l.IsDeleted
    left join `n8n-telemetry.salesforce_bq.Contact` as ct
        on ct.Id = cm.ContactId and not ct.IsDeleted
    left join `n8n-telemetry.marts.dim_crm_person` as pc
        on pc.contact_id = cm.ContactId
    left join `n8n-telemetry.marts.dim_crm_person` as pl
        on pl.lead_id = cm.LeadId and cm.ContactId is null
    where not cm.IsDeleted
        and date(cm.CreatedDate) >= date '2025-06-01'
        and date(cm.CreatedDate) < date '2026-12-01'
),

clean as (
    select *
    from members
    where email is not null
        and not regexp_contains(email, r'@n8n\.io\b')
        and not regexp_contains(email, r'@test')
),

-- One row per person-month for totals; segment/geo from the latest membership.
people as (
    select
        month,
        email,
        array_agg(segment order by member_created_at desc limit 1)[offset(0)] as segment,
        array_agg(region order by member_created_at desc limit 1)[offset(0)] as region,
        logical_or(bucket = 'organic') as is_organic,
        logical_or(bucket = 'linkedin') as is_linkedin
    from clean
    group by month, email
)
