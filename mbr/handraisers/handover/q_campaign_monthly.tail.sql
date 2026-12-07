select
    month,
    countif(campaign = 'n8n Talk to Sales Web Form') as talk_to_sales,
    countif(campaign = 'n8n license@n8n.io inbound email') as license_inbox,
    countif(campaign = 'n8n sales@n8n.io inbound email') as sales_inbox,
    countif(campaign not in ('n8n Talk to Sales Web Form', 'n8n license@n8n.io inbound email', 'n8n sales@n8n.io inbound email')) as other_campaigns,
    countif(campaign = 'n8n Talk to Sales Web Form' and segment in ('ENT', 'MM')) as talk_to_sales_ent_mm,
    countif(campaign = 'n8n license@n8n.io inbound email' and segment in ('ENT', 'MM')) as license_inbox_ent_mm,
    countif(campaign = 'n8n sales@n8n.io inbound email' and segment in ('ENT', 'MM')) as sales_inbox_ent_mm,
    countif(campaign not in ('n8n Talk to Sales Web Form', 'n8n license@n8n.io inbound email', 'n8n sales@n8n.io inbound email') and segment in ('ENT', 'MM')) as other_campaigns_ent_mm
from people
group by month
order by month
