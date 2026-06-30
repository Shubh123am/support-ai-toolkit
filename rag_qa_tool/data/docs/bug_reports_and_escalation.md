# Bug Reports & Escalation Process

## Triage Severity Levels
- **Sev 1 (Critical)**: Full outage or data loss affecting multiple customers. Page on-call engineer immediately via PagerDuty.
- **Sev 2 (High)**: Major feature broken for a single customer or subset of customers, no data loss. File a Jira ticket tagged `sev2`, response SLA is 4 business hours.
- **Sev 3 (Medium)**: Minor feature issue or cosmetic bug with a workaround available. SLA is 2 business days.
- **Sev 4 (Low)**: Cosmetic issue, no functional impact. Logged for the next sprint backlog review.

## What to Collect Before Escalating
Always gather before filing a ticket:
- Steps to reproduce
- Browser/OS or app version
- Account ID and timestamp of the issue
- Screenshot or screen recording if visual

## Escalation Path
1. Agent confirms the issue is reproducible or has sufficient evidence.
2. File in Jira under the `SUPPORT` project with severity tag.
3. For Sev 1/Sev 2, also post in the `#support-escalations` Slack channel with the Jira link.
4. Do not promise specific fix timelines to customers beyond "our engineering team is investigating" — only Tier 2+ leads can communicate ETAs.
