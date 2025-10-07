import { getClinicDisplayName, getClinicAbbreviation } from '../clinicUtils';

describe('clinicUtils', () => {
  describe('getClinicDisplayName', () => {
    it('should return correct display names for known clinic IDs', () => {
      expect(getClinicDisplayName('pine_valley_clinic')).toBe('Pine Valley Clinic');
      expect(getClinicDisplayName('oakwood_behavioral')).toBe('Oakwood Behavioral Health');
      expect(getClinicDisplayName('riverside_wellness')).toBe('Riverside Wellness Center');
      expect(getClinicDisplayName('default_clinic')).toBe('Default Clinic');
    });

    it('should format unknown clinic IDs properly', () => {
      expect(getClinicDisplayName('some_other_clinic')).toBe('Some Other Clinic');
      expect(getClinicDisplayName('test_clinic_id')).toBe('Test Clinic Id');
    });

    it('should handle null/undefined clinic IDs', () => {
      expect(getClinicDisplayName(null)).toBe('Unknown Clinic');
      expect(getClinicDisplayName(undefined)).toBe('Unknown Clinic');
      expect(getClinicDisplayName('')).toBe('Unknown Clinic');
    });
  });

  describe('getClinicAbbreviation', () => {
    it('should return correct abbreviations for known clinic IDs', () => {
      expect(getClinicAbbreviation('pine_valley_clinic')).toBe('PVC');
      expect(getClinicAbbreviation('oakwood_behavioral')).toBe('OBH');
      expect(getClinicAbbreviation('riverside_wellness')).toBe('RWC');
      expect(getClinicAbbreviation('default_clinic')).toBe('DEF');
    });

    it('should generate abbreviations for unknown clinic IDs', () => {
      expect(getClinicAbbreviation('some_other_clinic')).toBe('SOM');
      expect(getClinicAbbreviation('test_clinic_id')).toBe('TES');
    });

    it('should handle null/undefined clinic IDs', () => {
      expect(getClinicAbbreviation(null)).toBe('UNK');
      expect(getClinicAbbreviation(undefined)).toBe('UNK');
      expect(getClinicAbbreviation('')).toBe('UNK');
    });
  });
});
