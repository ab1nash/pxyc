# PHI Patterns - Regular Expressions for Structured PHI

## Overview

Regex pattern files for detecting the 18 HIPAA identifiers with predictable structures.

## Pattern File Format

Each line in pattern files:
```
pattern|rule_id|phi_type
```

Example:
```
\b\d{3}-\d{2}-\d{4}\b|ssn_dashed|SSN
\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b|phone_us|PHONE
```

## Coverage by HIPAA Identifier

| ID | Identifier | Pattern Files | Notes |
|----|-----------|--------------|-------|
| 1 | Names | (gazetteer-based) | Use dictionaries, not regex |
| 2 | Geographic | `geographic.patterns` | ZIP codes, addresses |
| 3 | Dates & Ages | `dates.patterns` | Multiple formats |
| 4-6 | Contact | `contact.patterns` | Phone, fax, email |
| 7-13 | IDs | `identifiers.patterns` | SSN, MRN, accounts, devices |
| 14-15 | Digital | `digital.patterns` | URLs, IPs |
| 16-18 | Other | (keyword-based) | Biometric refs, photos |

## Pattern Development Guidelines

1. **Test thoroughly** - Use unit tests for each pattern
2. **Avoid over-matching** - Be specific to reduce false positives
3. **Document** - Add comments explaining complex patterns
4. **Version control** - Track all changes with clear commit messages

## Performance

All patterns are **pre-compiled** at service startup for maximum speed.
Target: <100ms processing time for typical clinical note.
