import React, { useEffect } from 'react';
import { useTheme } from '../contexts/ThemeContext';

const ThemeProvider = ({ children }) => {
  const { colors } = useTheme();

  useEffect(() => {
    // Update CSS variables when theme changes
    const root = document.documentElement;
    root.style.setProperty('--primary-color', colors.primary);
    root.style.setProperty('--secondary-color', colors.secondary);
    root.style.setProperty('--gradient', colors.gradient);
    root.style.setProperty('--light-gradient', colors.lightGradient);
    root.style.setProperty('--background', colors.background);
    root.style.setProperty('--card-background', colors.cardBackground);
    root.style.setProperty('--text', colors.text);
    root.style.setProperty('--text-secondary', colors.textSecondary);
    root.style.setProperty('--border', colors.border);
    root.style.setProperty('--hover', colors.hover);
    root.style.setProperty('--selected', colors.selected);
  }, [colors]);

  return <>{children}</>;
};

export default ThemeProvider;
