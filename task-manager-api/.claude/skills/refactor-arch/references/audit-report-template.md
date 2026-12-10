# Architecture audit report template

```md
# Architecture Audit Report

Project: `<name>`  
Stack: `<language + framework>`  
Files: `<count>` analyzed | `<loc>` LOC  
Architecture: `<current map>`

## Phase 1 summary

- Database: `<engine/ORM or none>`
- Domain: `<evidence-based description>`
- Public surface: `<endpoint count and route source>`

## Summary

CRITICAL: `<n>` | HIGH: `<n>` | MEDIUM: `<n>` | LOW: `<n>`

## Findings

### [SEVERITY] Title

File: `relative/path:line`  
Description: observed condition.  
Impact: concrete risk or maintenance cost.  
Recommendation: safe, stack-appropriate action.

## Compatibility baseline

| Method | Path | Expected outcome |
|---|---|---|
| GET | `/health` | 200 |

## Refactoring plan (pending confirmation)

1. ...

---
Total: `<n>` findings

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Order findings by severity and preserve exact file paths. Do not include secrets verbatim; redact them.
