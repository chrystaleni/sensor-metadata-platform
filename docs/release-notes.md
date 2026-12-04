# Release notes

## Phase 4 — December 2026

Corrections from the quality control review of the Phase 3 release and from the Phase 4 acceptance tests.

### Security and access
- Each client has its own login failure budget behind nginx; `X-Real-IP` is trusted only from the nginx container (#70, #71).
- Department Administrators can no longer change users who also belong to other Departments; passwords must not be common, numeric or close to the username; usernames are unique regardless of case and ASCII only (#70, #71).
- The API documentation page needs sign-in; other sites cannot frame the app; exported text starting with "=" stays text (#70, #71).

### Data and interface
- **Pick on map** for device and network element locations, with a confirmation for points outside Cyprus (#70).
- Unique device and network element names per Department; line breaks, invisible characters and texts too long for Excel are refused (#70, #71).
- Menus and the Excel page follow the role; error messages are shown once, in plain words; cosmetic fixes (#70).

### Deployment, API and documentation
- An external PostgreSQL database is selected from `.env` only (`COMPOSE_FILE` with `compose.external-db.yml`); see the README.
- `/api/v1/openapi.json` also answers clients that ask for `application/json`, and the OpenAPI page lists the sign-in endpoints under `auth`.
- The example workbooks are in the backend image, so the full test suite also passes inside the container.
- The README explains backup and restore and describes the current release.
- The first install no longer fails at `migrate` (TCP health check), and browsers load the new release after an upgrade (#70).

### Upgrade notes
- No new migrations. Rebuild the images (`docker compose build`) and run `python manage.py migrate` as usual.
- New optional settings: `TRUSTED_PROXY_HOSTS`, `TRUSTED_PROXY_NETWORKS`, and for an external database `EXTERNAL_POSTGRES_HOST` and `EXTERNAL_POSTGRES_PORT`.

### Known limitations
- The map basemap and the Swagger UI page load files from the internet.
- Department Administrators can change the shared lists, as designed in Phase 2; waiting for confirmation from KIOS.
- The OpenStreetMap basemap shows local place names, which are Turkish in the area not under the control of the Republic of Cyprus.

## Phase 3 — November 2026

The first complete release of the Sensor Metadata Management Platform: a React/Vite frontend, a Django REST Framework backend and PostgreSQL/PostGIS, run together with Docker Compose. The backend uses Django instead of the FastAPI named in the Phase 2 design, at the client's request.

### Metadata
- Measurements, Physical Devices and Network Elements per Department, with required relationships: a measurement always has a device, a network element, a type and a unit (#27).
- Network elements store external identifiers, DMA and Strategic model IDs, network area, elevation and address. Physical devices store communication parameters. Measurements store customer and meter accounts and a separate data collection configuration (#27, #37, #38).
- PostGIS locations and geometries in WGS84: points for devices; points, lines and polygons for network elements (#27).
- Search across native and linked fields, sorting and pagination (#27).
- Shared controlled lists (measurement types and units, device and element types) owned by the Platform Department (#27, #33).
- Logical deletion (**Archive**): a record that active records still use cannot be archived (#27). Department and System Administrators see archived records, and can restore them or delete them permanently (#48).

### Access and security
- Session sign-in and sign-out with login throttling, idle and absolute session timeouts, and CSRF protection.
- Four roles (Viewer, Editor, Department Administrator, System Administrator), membership in several Departments, and Department isolation, where records of other Departments return 404.
- Read-only, Department-scoped API keys in the `X-API-Key` header. A key is shown once and stored as a hash, and it can expire or be revoked (#34).
- User administration: create, deactivate, and reset passwords (System Administrators) (#37, #43). System Administrators also reactivate and permanently delete users, delete empty Departments and Organisations, and delete revoked or expired API keys (#51).
- Department Administrators manage the shared lists (#50), as in Phase 2 Table 3.

### Excel
- All-or-nothing import with row-level errors for the platform template and for the client's own workbook layout (#27, #37).
- Excel workbook export of a Department in the client layout, which can be edited and imported again. The import refuses rows whose `Department` column names a different Department (#49).
- Single-table XLSX and CSV export.

### Interface
- Dashboard, record pages, GIS map with Greek basemap labels, Controlled Lists, Excel Import/Export, API Keys, Administration and Settings, with actions shown according to role (#30, #35, #36 Greek map labels, #37 administration screens).
- Log out from Settings (#44), a "Save" button with no technical wording (#45), a status badge that stays on one line (#42), and a map that returns to its default view for an empty Department (#49).
- OpenAPI documentation at `/api/v1/docs/` after sign-in.

### Upgrade notes
- The backend never migrates automatically. Run `python manage.py migrate` after every update. This release adds `api_keys.0002_optional_expiry`.
- Set `METADATA_PLATFORM_DEPARTMENT_ID` and `METADATA_ACCESS_POLICY=platform_security.access.DepartmentAccessPolicy` in `.env` (see the README).

### Known limitations
- Sign-in endpoints (`/api/v1/auth/…`) are documented in [session-authentication.md](development/session-authentication.md), not in the OpenAPI page.
- The map basemap needs an internet connection.
- `scripts/validate_disposable.sh` reads a developer's local `.env`. If that file sets `METADATA_PLATFORM_DEPARTMENT_ID`, the seed step fails; run the script with that variable unset.

### Added after the Phase 2 comparison
- Filters on the record tables (#52) and editing a user's role and Departments (#53).
- New client fields in the platform import template (#54) and a **Download template** button (#55).
- Login events in the application log; `LOG_LEVEL` sets the detail (#56).
- Names of archived shared values stay visible on records that use them (#57).
- **Show on map** from record details and search on the GIS Map (#58).
- Optional API-key expiration and Revoke for expired keys; migration `api_keys.0002` (#59).
- Invalid form fields are highlighted with their message (#60).
- User guide, extension guide and these release notes (#61).
