# MarketMind RBAC Roles & Permissions

Roles:

- `admin`
- `analyst`
- `executive`

Permission model (coarse-grained):

- **admin**: full access
- **analyst**:
  - view all intelligence pages
  - run analyses
  - generate reports
  - cannot manage users
- **executive**:
  - read-only access to dashboard + intelligence pages
  - can view reports and risk/regulatory/market pages
  - cannot run workflows, trigger analyses, or manage users

Planned enforcement points:

- API endpoints guarded via backend `require_roles()` dependency.
- Frontend action buttons conditionally hidden based on `role.permissions` from `GET /api/auth/permissions`.
