/**
 * Utility functions for handling medical codes in various formats
 */

/**
 * Format a code for display
 * @param {string|Object} code - Code in either string or object format
 * @returns {string} Formatted code string
 */
export const formatCode = (code) => {
  if (!code) return '';
  
  if (typeof code === 'object') {
    return code.description 
      ? `${code.code}: ${code.description}`
      : code.code || '';
  }
  
  return code;
};

/**
 * Extract code string from code object or string
 * @param {string|Object} code - Code in either format
 * @returns {string} Just the code string
 */
export const extractCodeString = (code) => {
  if (!code) return '';
  
  if (typeof code === 'object') {
    return code.code || '';
  }
  
  return code;
};

/**
 * Extract all code strings from an array
 * @param {Array} codes - Array of codes in any format
 * @returns {Array<string>} Array of code strings
 */
export const extractCodeStrings = (codes) => {
  if (!Array.isArray(codes)) return [];
  
  return codes.map(extractCodeString).filter(Boolean);
};

/**
 * Format codes array for display
 * @param {Array} codes - Array of codes in any format
 * @param {string} separator - Separator between codes (default: ', ')
 * @returns {string} Formatted string of codes
 */
export const formatCodesForDisplay = (codes, separator = ', ') => {
  if (!Array.isArray(codes) || codes.length === 0) return 'N/A';
  
  return codes.map(formatCode).join(separator);
};

/**
 * Check if codes array has any items
 * @param {Array} codes - Array of codes
 * @returns {boolean} True if has codes
 */
export const hasCodes = (codes) => {
  return Array.isArray(codes) && codes.length > 0;
};

