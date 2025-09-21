/**
 * Form Behavior Configurations
 * Centralized configuration for different form use cases
 * composition as a design pattern
 */

export const FORM_BEHAVIORS = {
  // Traditional step-by-step form (Patient Intake)
  STEP_BY_STEP: {
    behavior: 'default',
    config: {
      showSubmitButton: true,
      submitButtonText: 'Continue',
      requireValidation: true,
      buttonSize: 'medium'
    }
  },

  // Auto-save form (Edit Patient)
  AUTO_SAVE: {
    behavior: 'auto-save',
    config: {
      showSubmitButton: false,
      autoSaveDelay: 500,
      validateOnChange: true
    }
  },

  // View-only form (Read-only display)
  VIEW_ONLY: {
    behavior: 'view-only',
    config: {
      showSubmitButton: false,
      readOnly: true
    }
  },

  // Quick edit form (Inline editing)
  QUICK_EDIT: {
    behavior: 'auto-save',
    config: {
      showSubmitButton: true,
      submitButtonText: 'Save',
      autoSaveDelay: 1000,
      buttonSize: 'small'
    }
  },

  // Bulk edit form (Multiple records)
  BULK_EDIT: {
    behavior: 'default',
    config: {
      showSubmitButton: true,
      submitButtonText: 'Save All Changes',
      requireValidation: false,
      buttonSize: 'large'
    }
  },

  // Modal form (In dialog)
  MODAL: {
    behavior: 'default',
    config: {
      showSubmitButton: true,
      submitButtonText: 'Save',
      buttonSize: 'medium'
    }
  }
};

/**
 * Get behavior configuration by name
 */
export const getBehaviorConfig = (behaviorName) => {
  return FORM_BEHAVIORS[behaviorName] || FORM_BEHAVIORS.STEP_BY_STEP;
};

/**
 * Create custom behavior configuration
 */
export const createBehaviorConfig = (overrides = {}) => {
  return {
    behavior: 'default',
    config: {
      showSubmitButton: true,
      submitButtonText: 'Submit',
      requireValidation: true,
      buttonSize: 'medium',
      ...overrides
    }
  };
};
