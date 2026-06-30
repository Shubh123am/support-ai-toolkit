# Account Access & Password Reset

## Self-Service Password Reset
Customers can reset their own password via Settings > Security > Reset Password, which sends a reset link valid for 30 minutes. If the link expires, they must request a new one — links cannot be extended.

## Agent-Assisted Reset
If a customer cannot access the email on file:
1. Verify identity using two of: full name, billing zip code, last 4 digits of card on file, or most recent invoice number.
2. Never reset a password without identity verification, even if the customer sounds urgent or upset.
3. Use the Admin Console > Users > Force Password Reset to send a new reset link to the verified email on file. Do not set a temporary password manually.

## Account Lockouts
Accounts lock after 5 failed login attempts within 15 minutes. Lockout lasts 30 minutes and clears automatically. Agents can manually clear a lockout via Admin Console > Users > Clear Lockout after identity verification.

## Two-Factor Authentication (2FA) Issues
- Lost 2FA device: verify identity (see above), then disable 2FA from Admin Console > Users > Security > Disable 2FA. Instruct the customer to re-enable it immediately after logging in.
- Never disable 2FA based on a request made only through chat without identity verification — this is a common social-engineering vector.

## Account Access for Former Employees (Enterprise plans)
Enterprise admins can deprovision a former employee's seat via Admin Console > Team > Remove Member. This immediately revokes access; data ownership of any docs they created transfers to the workspace admin.
