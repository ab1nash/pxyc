# Frontend Utilities

## Clinic Utilities (`clinicUtils.js`)

Utility functions for handling clinic-related display formatting.

### Functions

#### `getClinicDisplayName(clinicId)`
Converts a clinic ID to a human-readable clinic name.

**Parameters:**
- `clinicId` (string): The clinic ID from the backend

**Returns:**
- `string`: Human-readable clinic name

**Examples:**
```javascript
getClinicDisplayName('pine_valley_clinic') // 'Pine Valley Clinic'
getClinicDisplayName('oakwood_behavioral') // 'Oakwood Behavioral Health'
getClinicDisplayName('unknown_clinic') // 'Unknown Clinic'
```

#### `getClinicAbbreviation(clinicId)`
Converts a clinic ID to a short abbreviation for compact display.

**Parameters:**
- `clinicId` (string): The clinic ID from the backend

**Returns:**
- `string`: Short clinic abbreviation

**Examples:**
```javascript
getClinicAbbreviation('pine_valley_clinic') // 'PVC'
getClinicAbbreviation('oakwood_behavioral') // 'OBH'
getClinicAbbreviation('unknown_clinic') // 'UNK'
```

### Usage in Components

```javascript
import { getClinicDisplayName } from '../utils/clinicUtils';

const MyComponent = () => {
  const { user } = useSelector((state) => state.auth);
  const clinicName = user?.clinic_id ? getClinicDisplayName(user.clinic_id) : 'Unknown Clinic';
  
  return <div>{clinicName}</div>;
};
```

### Clinic ID Mapping

| Clinic ID | Display Name | Abbreviation |
|-----------|--------------|--------------|
| `pine_valley_clinic` | Pine Valley Clinic | PVC |
| `oakwood_behavioral` | Oakwood Behavioral Health | OBH |
| `riverside_wellness` | Riverside Wellness Center | RWC |
| `default_clinic` | Default Clinic | DEF |

Unknown clinic IDs are automatically formatted by replacing underscores with spaces and capitalizing words.
