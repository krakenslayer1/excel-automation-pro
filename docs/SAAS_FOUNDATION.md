# SaaS Foundation Plan — Excel Automation Pro

Status: planning baseline for a compliant SaaS build. This document does not enable payments or claim legal clearance.

## 1. Founder and payment eligibility constraints

The operator has stated that they are resident/operating in Iran, have no registered company, and have no foreign business bank account.

- Do not create, activate, or route payments through Stripe, Paddle, or another processor using a nominee, borrowed identity, false address, VPN-based location masking, or an undisclosed beneficial owner.
- Stripe's published availability and restricted-business policies currently exclude Iran and dealings involving persons located in or resident in Iran. Paddle's supplier policy lists Iran as unsupported.
- Keep paid checkout disabled until a qualified sanctions/compliance professional confirms a lawful operating structure and a payment provider gives written onboarding approval for the actual beneficial owner, operating location, business, and payout account.
- Do not treat incorporation in another country, a virtual address, or a foreign bank account alone as sufficient eligibility.
- Product development, demo access, and non-payment testing can proceed separately, subject to applicable export-control and sanctions advice.

## 2. Current application baseline

The existing product is a Streamlit application with multi-file XLSX/XLS/CSV ingestion, data cleaning and row-level quality flags, sales KPIs and interactive filters, Excel and PDF report generation, and session-state storage of generated report bytes.

It is a working demo, not yet a multi-tenant SaaS. Session state is not a durable user/account system, and the current app has no authentication, tenant isolation, durable usage ledger, billing, or production-grade file lifecycle controls.

## 3. Recommended staged architecture

Preserve the current Streamlit app as the analysis engine and demo while separating SaaS concerns behind service boundaries.

### Stage A — security and product foundation (no payments)
1. Add a deployment configuration with explicit demo mode and upload limits.
2. Add privacy notice, terms placeholder, support contact placeholder, and clear data-retention statement before collecting real customer data.
3. Enforce server-side file count, byte-size, extension, and content validation; never trust browser-provided MIME types.
4. Use per-job temporary directories, random identifiers, cleanup in a finally block, and no persistent raw-file storage by default.
5. Add structured logs that exclude spreadsheet contents, customer emails, filenames where sensitive, and secrets.
6. Add tests for malformed files, oversized files, duplicate rows, invalid dates, and cross-session isolation.

### Stage B — accounts and usage (still no payments)
Recommended production direction:
- API: FastAPI, with typed request/response schemas.
- Database: PostgreSQL; SQLite only for local development/tests.
- ORM/migrations: SQLAlchemy + Alembic.
- Authentication: managed OIDC provider or a carefully implemented email-verification flow; store password hashes only if passwords are self-managed.
- Tenant model: every user-owned object and usage record carries an account/tenant ID; enforce authorization in the service layer and database queries.
- Usage ledger: append-only processing events; enforce quotas atomically on the server, not in the browser.
- Storage: private object storage with short-lived signed download links if persistence is later required. Default to ephemeral processing and deletion.

### Stage C — plans and payments (feature-flagged OFF)
Proposed plan limits are experiments, not promises:
- Free: 5 jobs/month, 10 MB per file.
- Starter: 100 jobs/month, 50 MB per file.
- Pro: 500 jobs/month, 200 MB per file.
- Business: 2,000 jobs/month, 200 MB per file.

Do not expose a paid checkout button or collect card details until payment-provider eligibility is confirmed. Once eligible, implement provider-hosted checkout, verified webhook signatures, idempotent event handling, subscription state reconciliation, cancellation, refunds, invoices, and tax handling. Never store card data.

## 4. Data model proposal

- users: id, email, email_verified_at, created_at, disabled_at
- tenants: id, name, owner_user_id, created_at
- tenant_memberships: tenant_id, user_id, role
- processing_jobs: id, tenant_id, status, created_at, completed_at, input_bytes, input_file_count, output_metadata, expires_at
- usage_events: id, tenant_id, job_id, event_type, quantity, occurred_at
- subscriptions: id, tenant_id, provider, provider_customer_id, provider_subscription_id, plan_key, status, period_start, period_end (create only after provider approval)

Never store spreadsheet rows in logs or analytics. Avoid retaining source files unless a user explicitly requests a saved workspace and retention controls are implemented.

## 5. Release gates

A public paid launch is blocked until all are true: legal/compliance review for the actual founder, location, service, target markets, and infrastructure; written payment-provider approval and a lawful payout route; authentication, tenant isolation, quota enforcement, deletion, and backup/restore tests; privacy policy, terms, refund/cancellation policy, and support process; security review and load testing; monitoring and incident-response procedure.

## 6. Immediate next engineering tasks

1. Add security tests around uploads and temporary-file cleanup.
2. Extract report generation behind a stable service interface without changing current demo results.
3. Add a minimal API contract for a future processing job.
4. Add account/tenant schema migrations only after choosing the deployment database and identity provider.
5. Keep payment integration behind a disabled feature flag until the release gates above are met.
