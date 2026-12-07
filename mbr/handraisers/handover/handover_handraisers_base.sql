-- Handraisers for the Marketing MBR on the sales team's basis (agreed with Amine Ladiki, 3 Dec 2026).
-- People in marts.dim_crm_person with is_handraiser, counted once in the month of last_handed_to_sales_at.
-- Same basis as the gold slg_handraisers metric and the n8n Company Overview app (dataflow/adhoc/handraisers.sql).
-- Campaign = the campaign behind the last handover. Segment = the person's current segment.
-- Region = reporting_region (customer geography): AMER, LATAM, EMEA, APAC, else Unknown (incl. Sanctioned).
-- A later handover moves a person to a later month, so closed months can shrink.
-- Fix: free-mail people matched to the "Google" account (001cj00000rVaARAA0, gmail.com contacts) inherit that
-- account's ENT segment and AMER region in the mart; their own lead records are SMB. They count as SMB, and
-- region Unknown when it came from the account. 110 people in Nov 2026, 21 in Oct 2026.
-- Run with one of the q_*.tail.sql files in this folder appended.
with base as (
    select
        *,
        coalesce(salesforce_account_id = '001cj00000rVaARAA0' and email_domain = 'gmail.com', false) as is_google_mismatch
    from `n8n-telemetry.marts.dim_crm_person`
    where is_handraiser
),

people as (
    select
        date_trunc(date(last_handed_to_sales_at), month) as month,
        person_id,
        coalesce(last_handover_campaign_name, 'Unknown') as campaign,
        case
            when is_google_mismatch then 'SMB'
            when segment in ('ENT', 'MM', 'SMB') then segment
            else 'Unknown'
        end as segment,
        case
            when is_google_mismatch and reporting_geo_source = 'account' then 'Unknown'
            when reporting_region in ('AMER', 'LATAM', 'EMEA', 'APAC') then reporting_region
            else 'Unknown'
        end as region,
        is_google_mismatch
    from base
    where last_handed_to_sales_at >= timestamp('2025-06-01')
        and last_handed_to_sales_at < timestamp('2026-12-01')
)
