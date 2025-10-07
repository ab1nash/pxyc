/**
 * Clinic utility functions
 */

/**
 * Convert clinic_id to a readable clinic name
 * @param {string} clinicId - The clinic ID from the backend
 * @returns {string} - Human-readable clinic name
 */
export const getClinicDisplayName = (clinicId) => {
  if (!clinicId) return 'Unknown Clinic';
  
  const clinicNameMap = {
    'pine_valley_clinic': 'Pine Valley Clinic',
    'oakwood_behavioral': 'Oakwood Behavioral Health',
    'riverside_wellness': 'Riverside Wellness Center',
    'default_clinic': 'Default Clinic',
  };
  
  return clinicNameMap[clinicId] || clinicId.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
};

/**
 * Get clinic abbreviation for compact display
 * @param {string} clinicId - The clinic ID from the backend
 * @returns {string} - Short clinic abbreviation
 */
export const getClinicAbbreviation = (clinicId) => {
  if (!clinicId) return 'UNK';
  
  const abbreviationMap = {
    'pine_valley_clinic': 'PVC',
    'oakwood_behavioral': 'OBH',
    'riverside_wellness': 'RWC',
    'default_clinic': 'DEF',
  };
  
  return abbreviationMap[clinicId] || clinicId.substring(0, 3).toUpperCase();
};
