
select
    c.month,
    c.campaign_label,
    count(distinct c.email) as people,
    count(distinct if(regexp_contains(c.email, r'@(gmail|googlemail|yahoo|hotmail|outlook|live|icloud|me|aol|proton|protonmail|gmx|mail|yandex|qq|163|126|zoho)\.'), c.email, null)) as free_mail
from clean as c
where c.month >= date '2026-10-01'
group by 1, 2
order by 1, 2
