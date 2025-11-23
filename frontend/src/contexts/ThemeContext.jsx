import React, { createContext, useContext, useState, useEffect } from 'react';

/**
 * CENTRALIZED THEME CONFIGURATION
 * 
 * TurtleRCM Brand Colors (Sea Turtle Green - Soft):
 * - Primary: #4a8a77
 * - Secondary: #3d7365
 * 
 * Colors are desaturated for reduced eye strain while maintaining brand identity.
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
  primary: '#4a8a77',
  secondary: '#3d7365',
  gradient: 'linear-gradient(135deg, #4a8a77 0%, #3d7365 100%)',
  lightGradient: 'linear-gradient(135deg, rgba(74, 138, 119, 0.1) 0%, rgba(61, 115, 101, 0.1) 100%)',
  background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
  cardBackground: '#ffffff',
  text: '#374151',
  textSecondary: '#6b7280',
  border: '#e5e7eb',
  hover: 'rgba(74, 138, 119, 0.1)',
  selected: 'rgba(74, 138, 119, 0.2)',
};

// Predefined color schemes with balanced, eye-friendly gradients
// Colors are desaturated for reduced eye strain while maintaining character
const colorSchemes = {
  turtle: {
    primary: '#4a8a77',
    secondary: '#3d7365',
    gradient: 'linear-gradient(135deg, #4a8a77 0%, #3d7365 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(74, 138, 119, 0.1) 0%, rgba(61, 115, 101, 0.1) 100%)',
  },
  blue: {
    primary: '#7a8ed6',
    secondary: '#6b7ec2',
    gradient: 'linear-gradient(135deg, #7a8ed6 0%, #6b7ec2 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(122, 142, 214, 0.1) 0%, rgba(107, 126, 194, 0.1) 100%)',
  },
  green: {
    primary: '#4ca584',
    secondary: '#3f8f71',
    gradient: 'linear-gradient(135deg, #4ca584 0%, #3f8f71 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(76, 165, 132, 0.1) 0%, rgba(63, 143, 113, 0.1) 100%)',
  },
  purple: {
    primary: '#9b7dd6',
    secondary: '#8769c2',
    gradient: 'linear-gradient(135deg, #9b7dd6 0%, #8769c2 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(155, 125, 214, 0.1) 0%, rgba(135, 105, 194, 0.1) 100%)',
  },
  pink: {
    primary: '#d96ba1',
    secondary: '#c5598e',
    gradient: 'linear-gradient(135deg, #d96ba1 0%, #c5598e 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(217, 107, 161, 0.1) 0%, rgba(197, 89, 142, 0.1) 100%)',
  },
  orange: {
    primary: '#d6a557',
    secondary: '#c29548',
    gradient: 'linear-gradient(135deg, #d6a557 0%, #c29548 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(214, 165, 87, 0.1) 0%, rgba(194, 149, 72, 0.1) 100%)',
  },
  teal: {
    primary: '#4ca69b',
    secondary: '#3f9187',
    gradient: 'linear-gradient(135deg, #4ca69b 0%, #3f9187 100%)',
    lightGradient: 'linear-gradient(135deg, rgba(76, 166, 155, 0.1) 0%, rgba(63, 145, 135, 0.1) 100%)',
  },
};

export const ThemeProvider = ({ children }) => {
  const [currentScheme, setCurrentScheme] = useState('turtle');
  const [customColor, setCustomColor] = useState('#4a8a77');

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

    let [h, s, l] = hexToHsl(color);

    // Desaturate bright colors for eye comfort
    // Cap saturation to prevent fluorescent/harsh colors
    if (s > 65) {
      s = 50 + (s - 65) * 0.3; // Reduce high saturation significantly
    } else if (s > 50) {
      s = s * 0.85; // Moderate reduction for medium-high saturation
    }
    
    // Create a balanced gradient - noticeable but still eye-friendly
    // The goal is a harmonious gradient that's visible but not jarring
    let secondaryH, secondaryS, secondaryL;
    
    if (s < 20) {
      // For low saturation colors (grays), create a gentle shift
      secondaryH = (h + 20) % 360;
      secondaryS = Math.min(50, s + 15); // Cap at 50 for eye comfort
      secondaryL = Math.max(15, Math.min(85, l + (l > 50 ? -12 : 12)));
    } else {
      // For saturated colors, create a harmonious monochromatic shift
      // Moderate hue shift (10-15 degrees) for visible but pleasant gradient
      const hueShift = 12; // Balanced shift for noticeable effect
      secondaryH = (h + hueShift) % 360;
      secondaryS = Math.max(0, Math.min(50, s + (s < 40 ? 3 : -3))); // Cap at 50, slight adjustment
      secondaryL = Math.max(20, Math.min(80, l + (l > 50 ? -15 : 15))); // Moderate lightness change
    }
    
    // Convert back with adjusted saturation
    const primaryColor = hslToHex(h, s, l);

    const secondaryColor = hslToHex(secondaryH, secondaryS, secondaryL);

    return {
      primary: primaryColor,
      secondary: secondaryColor,
      gradient: `linear-gradient(135deg, ${primaryColor} 0%, ${secondaryColor} 100%)`,
      lightGradient: `linear-gradient(135deg, ${primaryColor}20 0%, ${secondaryColor}20 100%)`,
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
