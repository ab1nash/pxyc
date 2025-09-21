import React, { useState, useEffect, useCallback } from 'react';
import { Box, Button } from '@mui/material';

/**
 * Scalable Form Wrapper Component
 * Handles different form behaviors through composition and configuration
 */
const FormWrapper = ({
  children,
  onSubmit,
  initialData = {},
  behavior = 'default',
  config = {},
  onDataChange,
  showSubmitButton = true,
  submitButtonText = 'Submit',
  autoSaveDelay = 500,
  validateOnChange = false,
  ...props
}) => {
  const [formData, setFormData] = useState(initialData);
  const [isDirty, setIsDirty] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Update form data when initialData changes
  useEffect(() => {
    setFormData(initialData);
    setIsDirty(false);
  }, [initialData]);

  // Handle form data changes
  const handleDataChange = useCallback((newData) => {
    console.log('FormWrapper handleDataChange:', newData);
    setFormData(newData);
    setIsDirty(true);
    
    // Notify parent of data changes
    if (onDataChange) {
      onDataChange(newData);
    }
  }, [onDataChange]);

  // Auto-save behavior
  useEffect(() => {
    if (behavior === 'auto-save' && isDirty && formData) {
      const timeoutId = setTimeout(() => {
        if (onSubmit) {
          onSubmit(formData);
        }
      }, autoSaveDelay);
      
      return () => clearTimeout(timeoutId);
    }
  }, [formData, isDirty, behavior, onSubmit, autoSaveDelay]);

  // Handle form submission
  const handleSubmit = async (event) => {
    if (event) {
      event.preventDefault();
    }
    
    if (behavior === 'auto-save') {
      return; // Auto-save handles submission
    }

    setIsSubmitting(true);
    try {
      if (onSubmit) {
        await onSubmit(formData);
      }
      setIsDirty(false);
    } catch (error) {
      console.error('Form submission error:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  // Clone children and inject form behavior
  const enhancedChildren = React.Children.map(children, (child) => {
    if (React.isValidElement(child)) {
      return React.cloneElement(child, {
        formData,
        onDataChange: handleDataChange,
        behavior,
        config,
        validateOnChange,
        ...props
      });
    }
    return child;
  });

  return (
    <Box component="form" onSubmit={handleSubmit} {...props}>
      {enhancedChildren}
      
      {showSubmitButton && behavior !== 'auto-save' && (
        <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
          <Button
            type="submit"
            variant="contained"
            disabled={isSubmitting || (config.requireValidation && !isDirty)}
            size={config.buttonSize || 'medium'}
          >
            {isSubmitting ? 'Submitting...' : submitButtonText}
          </Button>
        </Box>
      )}
    </Box>
  );
};

export default FormWrapper;
