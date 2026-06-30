# Billing & Subscription Management

## Plan Changes
- **Upgrades** take effect immediately; the customer is charged a prorated amount for the remainder of the current billing cycle.
- **Downgrades** take effect at the start of the next billing cycle; no partial refund is issued for the current cycle.

## Failed Payments
1. On a failed charge, the system retries automatically after 3 days, then 7 days.
2. After the second failed retry, the account is moved to "Past Due" status and the customer receives an email. Features remain active for a 7-day grace period.
3. If payment is not resolved after the grace period, the account is downgraded to the Free tier automatically. No data is deleted.

## Invoices and Tax
Invoices are generated automatically and emailed on the billing date. Customers requesting a tax-exempt status must submit a valid exemption certificate to billing-support@company.internal before their next renewal; exemptions cannot be applied retroactively.

## Seat-Based Billing (Enterprise)
Enterprise plans are billed per seat. Adding a seat mid-cycle prorates the new seat's cost for the remainder of the cycle. Removing a seat does not reduce the current cycle's invoice but does reduce the next cycle's invoice.
