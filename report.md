# Bank Marketing Lead-to-Customer Report

Generated from the `bank-additional-full.csv` dataset.

## Executive summary

- Leads contacted: **41,176**
- Engaged (>=60s): **36,997** (89.9% of contacted)
- Converted: **4,639** (11.27% overall conversion)

- Top channel: **cellular** (conversion ~14.7%) vs telephone (~5.2%)
- Best month (by conversion rate): **MAR** (50.5%, 546 contacts)
- Busiest month: **MAY** (13,767 contacts, 6.4% conversion)
- Prior-campaign success dramatically lifts conversion (65.1% for `poutcome=success`)

## Key charts

- Funnel: charts/01_funnel.png
- Channel conversion: charts/02_channel.png
- Monthly trend: charts/03_monthly.png
- Lead quality: charts/04_lead_quality.png
- Contact frequency: charts/05_contact_frequency.png
- Segment performance (job): charts/06_segment_job.png
- Campaign comparison: charts/07_campaign_comparison.png

## Observations

1. High engagement: ~90% of contacted leads produce conversations >=60s — good contact quality.
2. Conversion concentrated: a small fraction of engaged leads convert (12.5% engaged→converted).
3. Channel gap: cellular significantly outperforms landline/telephone — consider prioritizing cellular outreach.
4. Prior success is a very strong signal — leads with prior `poutcome=success` convert at ~65%.
5. Diminishing returns: conversion rate drops after many contact attempts (compare single vs many contact conv rates).

## Recommendations

- Prioritize cellular contacts and reallocate dialer quotas accordingly.
- Target leads with `poutcome=success` first for high-yield conversion.
- Investigate why May has high volume but low conversion; consider messaging/campaign differences.
- Cap contact attempts per lead to avoid wasting effort on low-yield repeated contacts.

## Appendices

- KPIs JSON: `kpis.json`
