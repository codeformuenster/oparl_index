# OParl API Findings: Stadt Munster

Base URL: `https://oparl.stadt-muenster.de`

Explored on 2026-03-10. Vendor: SOMACOS GmbH & Co. KG (v1.6.0), product "Sitzungsmanagementsystem Session".

## Navigation Chain

```
/system
  └─ body: /bodies
       └─ data[0]: /bodies/0001  ("Stadt Munster", shortName "MS")
            ├─ organization: /bodies/0001/organizations
            ├─ person:       /bodies/0001/people
            ├─ meeting:      /bodies/0001/meetings
            ├─ paper:        /bodies/0001/papers
            ├─ membership:   /bodies/0001/memberships
            ├─ locationList: /bodies/0001/locations
            ├─ agendaItem:   /bodies/0001/agendaitems
            ├─ legislativeTermList: /bodies/0001/legislativeterms
            ├─ consultations: /bodies/0001/consultations
            └─ files:        /bodies/0001/files
```

There is exactly **one Body** ("Stadt Munster"). All data lives under `/bodies/0001/`.

## Pagination

All list endpoints return paginated responses with 25 elements per page.

Response structure:
```json
{
  "data": [...],
  "pagination": { "elementsPerPage": 25, "currentPage": 1 },
  "links": {
    "first": "...url...",
    "self":  "...url...",
    "next":  "...url?page=2",   // absent on last page
    "prev":  "...url?page=N"    // absent on first page
  }
}
```

Page beyond the last valid page returns HTTP 401 (not 404 as you might expect).

## Data Volumes (approximate)

| Endpoint        | Pages | Est. Total Items |
|-----------------|-------|------------------|
| organizations   | 8     | ~177             |
| people          | many  | paginated        |
| meetings        | many  | paginated        |
| papers          | many  | paginated        |
| memberships     | many  | paginated        |
| locations       | many  | paginated        |
| consultations   | many  | paginated        |
| files           | many  | paginated        |
| legislativeterms| 1     | 1                |

Organizations: 8 pages (7 full x 25 + 2 = 177 total).

## Organization ID Patterns

Organization IDs use two distinct prefixes indicating their type:

- **`at/`** (Amt/department): administrative departments and offices
  - Example: `/organizations/at/100334` = "Amt fur Bevolkerungsschutz, Feuerwehr und Rettungsdienst"
  - These have `shortName` (department number like "66", "51") and `startDate`/`endDate`
  - The list endpoint only shows: `id`, `type`, `body`, `name`, `shortName`, `startDate`, `endDate`, `created`, `modified`

- **`gr/`** (Gremium/committee): political committees, factions, councils
  - Example: `/organizations/gr/22` = "Ausschuss fur Kinder, Jugendliche und Familien" (shortName "AKJF")
  - These have richer data when fetched individually: `membership` (array of URLs), `meeting` (URL to meeting list), `location`
  - The list endpoint shows the same minimal fields as `at/`; the extra fields only appear on single-object fetch

The organizations list is sorted newest-first (by `created` desc).

## Individual Organization Object (gr/ type, full detail)

When fetching a single `gr/` organization, you get additional fields not in the list:
```json
{
  "id": "https://oparl.stadt-muenster.de/bodies/0001/organizations/gr/22",
  "type": "https://schema.oparl.org/1.1/Organization",
  "body": "...",
  "name": "Ausschuss fur Kinder, Jugendliche und Familien",
  "shortName": "AKJF",
  "membership": ["...url...", "...url...", ...],   // ~150 membership URLs
  "meeting": ".../organizations/gr/22/meetings",   // URL to this org's meetings
  "location": { ... },                             // embedded Location object
  "created": "...",
  "modified": "..."
}
```

## Person Object

Fields: `id`, `type`, `body`, `name`, `familyName`, `givenName`, `formOfAddress`, `title` (array), `gender`, `phone` (array), `email` (array), `location` (URL), `locationObject` (embedded Location), `membership` (embedded array of Membership objects), `web`, `created`, `modified`.

Notes:
- `title` is an array (e.g. `["Dr."]`), not a string
- `phone` and `email` are arrays
- `membership` is embedded (not URLs like in Organization)
- `locationObject` is an embedded Location with `streetAddress`, `postalCode`, `subLocality`, `locality`
- `gender` uses German values: "mannlich", "weiblich"
- `web` is often empty string `""`

## Meeting Object

Fields: `id`, `type`, `name`, `start`, `end`, `location` (embedded Location or null), `organization` (array of org URLs), `invitation` (embedded File or null), `agendaItem` (embedded array of AgendaItem or null), `created`, `modified`.

Notes:
- `name` is typically just "Sitzung" (generic)
- `organization` is an array of URLs (a meeting can belong to multiple orgs)
- `invitation` is an embedded File object with `accessUrl` and `downloadUrl` for PDFs
- `agendaItem` array can be null if not yet published
- `start`/`end` use ISO 8601 with timezone (`+01:00`)
- `end` sometimes shows `T00:00:00` which seems like a placeholder for unknown end time

## AgendaItem Object (embedded in Meeting)

Fields: `id`, `type`, `meeting` (URL), `number` (string like "1", "2"), `order` (integer), `name`, `public` (boolean), `consultation` (URL, optional), `created`, `modified`.

## Paper Object

Fields: `id`, `type`, `body`, `name`, `reference` (e.g. "A-M/0007/2026"), `date`, `paperType`, `mainFile` (File, optional), `auxiliaryFile` (array of File), `underDirectionOf` (array of org URLs), `consultation` (embedded array of Consultation), `created`, `modified`.

Notes:
- `reference` follows pattern like `A-M/0007/2026`, `V/0123/2026`
- `paperType` examples: "Antrag an die BV Mitte", "Vorlage"
- `underDirectionOf` links to the responsible `at/` organization
- `consultation` embeds full Consultation objects linking paper to meetings

## Consultation Object

Fields: `id`, `type`, `paper` (URL), `agendaItem` (URL), `meeting` (URL), `organization` (array of org URLs), `role` (e.g. "Antrag"), `created`, `modified`.

## File Object

Fields: `id`, `type`, `name`, `fileName` (e.g. "00581706.pdf"), `mimeType`, `date`, `accessUrl`, `downloadUrl`, `created`, `modified`.

Notes:
- `accessUrl` pattern: `.../downloadfiles/a/XXXXXXXX.pdf` (inline view)
- `downloadUrl` pattern: `.../downloadfiles/XXXXXXXX.pdf` (download)
- All observed files are PDFs

## Membership Object

Fields: `id`, `type`, `person` (URL), `organization` (URL), `role`, `startDate`, `created`, `modified`.

Role examples: "Stellv. stimmberechtigtes Mitglied", "Ordentliches stimmberechtigtes Mitglied".

## Location Object

Fields: `id`, `type`, `streetAddress`, `postalCode`, `subLocality`, `locality`, `room` (in meeting locations), `created`, `modified`.

ID patterns: `pe/` (person), `rm/` (room/meeting), `gr/` (organization).

## Legislative Term

Only 1 term available: "16. Wahlzeit des Rates" (2014-06-12 to 2020-10-31). Appears incomplete/not maintained.

## Filtering

The `modified_since` URL parameter is accepted but does **not** appear to actually filter results - the same data is returned regardless. This may be a limitation of this particular SOMACOS installation.

## Quirks & Gotchas

1. **HTTP 401 for out-of-range pages**: Requesting a page beyond the last valid page returns 401 (Unauthorized) rather than 404 or an empty data array.
2. **Empty strings instead of null**: Many optional fields use `""` instead of `null` (e.g., `shortName`, `web`, `streetAddress`).
3. **`equivalent` field on Body**: Contains `[""]` (array with empty string) rather than being omitted or an empty array.
4. **`end` time on meetings**: Often `T00:00:00` which likely means "unknown" rather than midnight.
5. **Embedded vs. linked**: The same data type can be embedded or linked depending on context:
   - Person.membership = embedded Membership objects
   - Organization.membership = array of Membership URLs
   - Meeting.agendaItem = embedded AgendaItem objects
   - Meeting.organization = array of Organization URLs
6. **`consultations` vs `consultation`**: The Body endpoint uses `consultations` (plural), while Paper uses `consultation` (singular, embedded array). The spec uses `consultation` on Body.
7. **No `deleted` flag observed**: None of the objects we inspected had the `deleted: true` soft-delete flag.
8. **Sort order**: Lists appear sorted by most-recently-created first (descending).
