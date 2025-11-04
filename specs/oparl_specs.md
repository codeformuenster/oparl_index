# OParl Platform Specification - Technical Summary (v1.1)

## Overview
OParl is a standardized web service interface specification for accessing machine-readable information from parliamentary information systems. It enables anonymous, read-only access to public documents and data.

## Core Technical Requirements

### Protocol & Format
- **Protocol**: HTTP/HTTPS (HTTPS recommended)
- **Data Format**: JSON (UTF-8 without BOM, per RFC 7159)
- **API Style**: RESTful with hypermedia (Follow Your Nose principle)
- **CORS**: Required - `Access-Control-Allow-Origin: *` header must be sent

### URL Requirements
- Canonical URLs mandatory for all objects
- URLs must be stable and long-lived
- No session state (stateless access)
- Support for HTTP 301 redirects to canonical URLs

### Data Types
- JSON primitives: `object`, `array`, `integer`, `boolean`, `string`
- Special string types: `url`, `date` (yyyy-mm-dd), `date-time` (yyyy-mm-ddThh:mm:ss±hh:mm)
- ISO 8601 date/time format required

### Pagination
- External object lists with pagination support
- Required attributes: `data`, `pagination`, `links`
- `links.next` mandatory except on last page
- Stable sorting required

### Filtering
- URL parameters: `created_since`, `created_until`, `modified_since`, `modified_until`
- Parameter `omit_internal=true` to exclude embedded lists
- Filters preserved across pagination

### Incremental Updates (v1.1)
- Use `modified_since` parameter for synchronization
- Deleted objects marked with `deleted: true` attribute
- Soft delete pattern (objects remain accessible but flagged)

## Object Schema

### Mandatory Core Objects

**System** (Entry Point)
- `oparlVersion`: `https://schema.oparl.org/1.1/`
- `body`: External list of all bodies

**Body** (Municipality/Organization)
- `organization`, `person`, `meeting`, `paper`: External lists (mandatory)
- New in 1.1: `agendaItem`, `consultation`, `file`, `locationList`, `legislativeTermList`, `membership`

**Organization** (Committee/Faction)
- `name`, `body` (mandatory)
- `membership`, `meeting`, `consultation`

**Person**
- `name`, `body` (mandatory)
- `membership` embedded array

**Meeting**
- `name`, `start`, `organization` (mandatory)
- `agendaItem` embedded array
- `invitation`, `resultsProtocol`, `verbatimProtocol` files

**Paper** (Document/Motion)
- `name`, `body` (mandatory)
- `consultation` embedded array
- `mainFile`, `auxiliaryFile`

**File**
- `accessUrl` (mandatory)
- `downloadUrl` recommended with `Content-Disposition: attachment` header
- Checksums: `sha512Checksum` (recommended), `sha1Checksum` (deprecated)

**AgendaItem**
- `order` (mandatory, integer position)
- `meeting`, `consultation`

**Consultation** (Paper deliberation)
- `paper`, `agendaItem`, `meeting`

**Location** (GeoJSON support)
- `geojson`: Full GeoJSON Feature object

**Membership**
- `person`, `organization`
- `votingRight`, `startDate`, `endDate`

**LegislativeTerm**
- `name`, `startDate`, `endDate`

### Universal Object Properties
- `id` (URL), `type` (namespace URL): mandatory
- `created`, `modified`: mandatory for all objects (including embedded)
- `deleted`: boolean flag for soft deletes
- `license`: inheritance from System/Body if not specified
- `keyword`: optional categorization
- `web`: URL to HTML representation

## Version Compatibility
- OParl 1.1 is backwards compatible with 1.0 (semver compliant)
- Servers may support multiple versions via different endpoints
- `otherOparlVersions` in System object for version discovery

## Key Changes in 1.1
- `created`/`modified` now mandatory for all objects (including previously embedded ones)
- Six new external lists in Body for previously embedded objects
- New `omit_internal` parameter for efficient synchronization
- `locationObject` added (location will become primary in 2.0)
- SHA-512 checksums replace SHA-1
- `order` attribute mandatory for AgendaItem
- Deleted objects must be included when `modified_since` is set

## Implementation Notes
- Clients must handle unknown properties (extensibility)
- Servers should support gzip compression
- Conditional GET (`If-Modified-Since`, `If-None-Match`) recommended
- Chunked transfer encoding recommended for large files
- HTTP 410 recommended for deleted files