
, per_campaign as (
    select distinct c.month, c.campaign_label, c.email, p.segment
    from clean as c
    inner join people as p using (month, email)
)
select
    month,
    countif(campaign_label = 'Talk to Sales form') as talk_to_sales,
    countif(campaign_label = 'license@ inbox') as license_inbox,
    countif(campaign_label = 'sales@ inbox') as sales_inbox,
    countif(campaign_label = 'Business Plan form') as business_plan,
    countif(campaign_label = 'Embed contact form') as embed_form,
    countif(campaign_label = 'Paid LinkedIn') as paid_linkedin,
    countif(campaign_label = 'Talk to Sales form' and segment in ('ENT', 'MM')) as talk_to_sales_ent_mm,
    countif(campaign_label = 'license@ inbox' and segment in ('ENT', 'MM')) as license_inbox_ent_mm,
    countif(campaign_label = 'sales@ inbox' and segment in ('ENT', 'MM')) as sales_inbox_ent_mm,
    countif(campaign_label = 'Business Plan form' and segment in ('ENT', 'MM')) as business_plan_ent_mm,
    countif(campaign_label = 'Embed contact form' and segment in ('ENT', 'MM')) as embed_form_ent_mm,
    countif(campaign_label = 'Paid LinkedIn' and segment in ('ENT', 'MM')) as paid_linkedin_ent_mm
from per_campaign
group by month
order by month
