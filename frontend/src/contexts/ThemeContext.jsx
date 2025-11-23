import React, { createContext, useContext, useState, useEffect } from 'react';

/**
 * CENTRALIZED THEME CONFIGURATION
 * 
 * TurtleRCM Brand Colors (Sea Turtle Green):
 * - Primary: #2d7a5e
 * - Dark: #1a4d3a
 * - Light: #3d9a7e
 * 
 * This theme is used:
 * 1. As the default for all new users
 * 2. Always on the documentation site
 * 3. Throughout the application unless user changes it
 * 
 * To change the brand colors globally, update the 'turtle' scheme below.
 */

const ThemeContext = createContext();

// Default color palette - sea turtle green (TurtleRCM brand colors)
const defaultColors = {
  primary: '#2d7a5e',
  secondary: '#1f6349',
  gradient: 'linear-gradient(135deg, #2d7a5e 0%, #1f6349 100%)',
  lightGradient: 'linear-gradient(135deg, rgba(45, 122, 94, 0.1) 0%, rgba(31, 99, 73, 0.1) 100%)',
  background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
  cardBackground: '#ffffff',
  text: '#374151',
  textSecondary: '#6b7280',
  border: '#e5e7eb',
  hover: 'rgba(45, 122, 94, 0.1)',
  selected: 'rgba(45, 122, 94, 0.2)',
};

// Predefined color schemes with balanced, eye-friendly gradients
const colorSchemes = {
  turtle: {
    primary: '#2d7a5e',
    secondary: '#1f6349',
    gradient: 'linear-gradient(135deg, #2d7a5e 0%, #1f6349 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(45, 122, 94, 0.1) 0%, rgba(31, 99, 73, 0.1) 100%)',
  },
  blue: {
    primary: '#667eea',
    secondary: '#5563ce',
    gradient: 'linear-gradient(135deg, #667eea 0%, #5563ce 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(85, 99, 206, 0.1) 100%)',
  },
  green: {
    primary: '#10b981',
    secondary: '#0a9866',
    gradient: 'linear-gradient(135deg, #10b981 0%, #0a9866 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(10, 152, 102, 0.1) 100%)',
  },
  purple: {
    primary: '#8b5cf6',
    secondary: '#7748d8',
    gradient: 'linear-gradient(135deg, #8b5cf6 0%, #7748d8 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(139, 92, 246, 0.1) 0%, rgba(119, 72, 216, 0.1) 100%)',
  },
  pink: {
    primary: '#ec4899',
    secondary: '#d43780',
    gradient: 'linear-gradient(135deg, #ec4899 0%, #d43780 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(236, 72, 153, 0.1) 0%, rgba(212, 55, 128, 0.1) 100%)',
  },
  orange: {
    primary: '#f59e0b',
    secondary: '#db8907',
    gradient: 'linear-gradient(135deg, #f59e0b 0%, #db8907 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(219, 137, 7, 0.1) 100%)',
  },
  teal: {
    primary: '#14b8a6',
    secondary: '#0f9888',
    gradient: 'linear-gradient(135deg, #14b8a6 0%, #0f9888 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(20, 184, 166, 0.1) 0%, rgba(15, 152, 136, 0.1) 100%)',
  },
};

export const ThemeProvider = ({ children }) => {
  const [currentScheme, setCurrentScheme] = useState('turtle');
  const [customColor, setCustomColor] = useState('#2d7a5e');

  // Load saved theme from localStorage
  useEffect(() => {
    const savedScheme = localStorage.getItem('theme-scheme');
    const savedCustomColor = localStorage.getItem('theme-custom-color');
    
    if (savedScheme) {
      setCurrentScheme(savedScheme);
    }
    if (savedCustomColor) {
      setCustomColor(savedCustomColor);
    }
  }, []);

  // Generate custom color scheme with beautiful fade gradients
  const generateCustomScheme = (color) => {
    // Convert hex to HSL for better color manipulation
    const hexToHsl = (hex) => {
      const r = parseInt(hex.slice(1, 3), 16) / 255;
      const g = parseInt(hex.slice(3, 5), 16) / 255;
      const b = parseInt(hex.slice(5, 7), 16) / 255;
      
      const max = Math.max(r, g, b);
      const min = Math.min(r, g, b);
      let h, s, l = (max + min) / 2;
      
      if (max === min) {
        h = s = 0;
      } else {
        const d = max - min;
        s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
        switch (max) {
          case r: h = (g - b) / d + (g < b ? 6 : 0); break;
          case g: h = (b - r) / d + 2; break;
          case b: h = (r - g) / d + 4; break;
          default: h = 0; break;
        }
        h /= 6;
      }
      
      return [h * 360, s * 100, l * 100];
    };

    const hslToHex = (h, s, l) => {
      l /= 100;
      const a = s * Math.min(l, 1 - l) / 100;
      const f = n => {
        const k = (n + h / 30) % 12;
        const color = l - a * Math.max(Math.min(k - 3, 9 - k, 1), -1);
        return Math.round(255 * color).toString(16).padStart(2, '0');
      };
      return `#${f(0)}${f(8)}${f(4)}`;
    };

    const [h, s, l] = hexToHsl(color);
    
    // Create a balanced gradient - noticeable but still eye-friendly
    // The goal is a harmonious gradient that's visible but not jarring
    let secondaryH, secondaryS, secondaryL;
    
    if (s < 20) {
      // For low saturation colors (grays), create a gentle shift
      secondaryH = (h + 20) % 360;
      secondaryS = Math.min(100, s + 15);
      secondaryL = Math.max(15, Math.min(85, l + (l > 50 ? -12 : 12)));
    } else {
      // For saturated colors, create a harmonious monochromatic shift
      // Moderate hue shift (10-15 degrees) for visible but pleasant gradient
      const hueShift = 12; // Balanced shift for noticeable effect
      secondaryH = (h + hueShift) % 360;
      secondaryS = Math.max(0, Math.min(100, s + (s < 50 ? 3 : -3))); // Slight saturation adjustment
      secondaryL = Math.max(20, Math.min(80, l + (l > 50 ? -15 : 15))); // Moderate lightness change
    }
    
    const secondaryColor = hslToHex(secondaryH, secondaryS, secondaryL);

    return {
      primary: color,
      secondary: secondaryColor,
      gradient: `linear-gradient(135deg, ${color} 0%, ${secondaryColor} 100%)`,
      lightGradient: `linear-gradient(135deg, ${color}20 0%, ${secondaryColor}20 100%)`,
    };
  };

  const getCurrentColors = () => {
    if (currentScheme === 'custom') {
      return {
        ...defaultColors,
        ...generateCustomScheme(customColor),
      };
    }
    return {
      ...defaultColors,
      ...colorSchemes[currentScheme],
    };
  };

  const changeColorScheme = (scheme) => {
    setCurrentScheme(scheme);
    localStorage.setItem('theme-scheme', scheme);
  };

  const changeCustomColor = (color) => {
    setCustomColor(color);
    setCurrentScheme('custom');
    localStorage.setItem('theme-custom-color', color);
    localStorage.setItem('theme-scheme', 'custom');
  };

  const value = {
    colors: getCurrentColors(),
    currentScheme,
    customColor,
    colorSchemes,
    changeColorScheme,
    changeCustomColor,
  };

  return (
    <ThemeContext.Provider value={value}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};
