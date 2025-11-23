import React, { createContext, useContext, useState, useEffect } from 'react';

/**
 * CENTRALIZED THEME CONFIGURATION
 * 
 * TurtleRCM Brand Colors (Sea Turtle Green):
 * - Primary: #2d7a5e
 * - Secondary: #1a4d3a
 * 
 * Colors match the documentation site theme.
 * 
 * This theme is used:
 * 1. As the default for all new users
 * 2. Always on the documentation site
 * 3. Throughout the application unless user changes it
 * 
 * To change the brand colors globally, update the 'turtle' scheme below.
 */

// Saturation control: 0 = desaturated/soft colors, 100 = fully saturated
// Adjust this value between 0-100 to find your preferred saturation level
const SATURATION_PERCENT = 58;

const ThemeContext = createContext();

// Helper function to interpolate between desaturated and saturated colors
const interpolateColor = (desaturated, saturated, percent) => {
  const d = parseInt(desaturated.slice(1), 16);
  const s = parseInt(saturated.slice(1), 16);
  const t = percent / 100;

  const dr = (d >> 16) & 0xff;
  const dg = (d >> 8) & 0xff;
  const db = d & 0xff;

  const sr = (s >> 16) & 0xff;
  const sg = (s >> 8) & 0xff;
  const sb = s & 0xff;

  const r = Math.round(dr + (sr - dr) * t);
  const g = Math.round(dg + (sg - dg) * t);
  const b = Math.round(db + (sb - db) * t);

  return '#' + ((r << 16) | (g << 8) | b).toString(16).padStart(6, '0');
};

// Color definitions: [desaturated, saturated]
const turtleColors = {
  primary: interpolateColor('#5a9384', '#2d7a5e', SATURATION_PERCENT),
  secondary: interpolateColor('#4a7a6d', '#1a4d3a', SATURATION_PERCENT),
};

// Default color palette - sea turtle green (TurtleRCM brand colors)
const defaultColors = {
  primary: turtleColors.primary,
  secondary: turtleColors.secondary,
  gradient: `linear-gradient(135deg, ${turtleColors.primary} 0%, ${turtleColors.secondary} 100%)`,
  lightGradient: `linear-gradient(135deg, ${turtleColors.primary}20 0%, ${turtleColors.secondary}20 100%)`,
  background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
  cardBackground: '#ffffff',
  text: '#374151',
  textSecondary: '#6b7280',
  border: '#e5e7eb',
  hover: `${turtleColors.primary}20`,
  selected: `${turtleColors.primary}33`,
};

// Predefined color schemes with balanced, eye-friendly gradients
// Colors interpolate between desaturated and saturated based on SATURATION_PERCENT
const colorSchemes = {
  turtle: {
    primary: interpolateColor('#5a9384', '#2d7a5e', SATURATION_PERCENT),
    secondary: interpolateColor('#4a7a6d', '#1a4d3a', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
  blue: {
    primary: interpolateColor('#8a9dcc', '#7a8ed6', SATURATION_PERCENT),
    secondary: interpolateColor('#7a8db8', '#6b7ec2', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
  green: {
    primary: interpolateColor('#6db08f', '#4ca584', SATURATION_PERCENT),
    secondary: interpolateColor('#5d9d7e', '#3f8f71', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
  purple: {
    primary: interpolateColor('#a992cc', '#9b7dd6', SATURATION_PERCENT),
    secondary: interpolateColor('#9882b8', '#8769c2', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
  pink: {
    primary: interpolateColor('#cc8aad', '#d96ba1', SATURATION_PERCENT),
    secondary: interpolateColor('#b87a9a', '#c5598e', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
  orange: {
    primary: interpolateColor('#c9b085', '#d6a557', SATURATION_PERCENT),
    secondary: interpolateColor('#b39d75', '#c29548', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
  teal: {
    primary: interpolateColor('#6db0a6', '#4ca69b', SATURATION_PERCENT),
    secondary: interpolateColor('#5d9d93', '#3f9187', SATURATION_PERCENT),
    get gradient() { return `linear-gradient(135deg, ${this.primary} 0%, ${this.secondary} 100%)`; },
    get lightGradient() { return `linear-gradient(135deg, ${this.primary}20 0%, ${this.secondary}20 100%)`; },
  },
};

export const ThemeProvider = ({ children }) => {
  const [currentScheme, setCurrentScheme] = useState('turtle');
  const [customColor, setCustomColor] = useState(turtleColors.primary);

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
