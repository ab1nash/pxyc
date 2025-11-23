import React from 'react';

/**
 * TurtleLogo - Themed turtle logo that adapts to the app's color scheme
 * @param {string} color - The primary color for the logo
 * @param {number} size - Size of the logo in pixels (default: 48)
 */
const TurtleLogo = ({ color = '#4a8a77', size = 48 }) => {
  // Calculate if we need a darker or lighter shade for better contrast
  // Convert hex to RGB
  const hexToRgb = (hex) => {
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
      r: parseInt(result[1], 16),
      g: parseInt(result[2], 16),
      b: parseInt(result[3], 16)
    } : { r: 0, g: 0, b: 0 };
  };

  // Calculate relative luminance for contrast checking
  const getLuminance = (rgb) => {
    const { r, g, b } = rgb;
    const [rs, gs, bs] = [r, g, b].map(c => {
      c = c / 255;
      return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs;
  };

  // Darken or lighten color based on luminance
  const adjustColor = (hex, amount) => {
    const rgb = hexToRgb(hex);
    const adjusted = {
      r: Math.max(0, Math.min(255, rgb.r + amount)),
      g: Math.max(0, Math.min(255, rgb.g + amount)),
      b: Math.max(0, Math.min(255, rgb.b + amount))
    };
    return `rgb(${adjusted.r}, ${adjusted.g}, ${adjusted.b})`;
  };

  const rgb = hexToRgb(color);
  const luminance = getLuminance(rgb);
  
  // For very light colors, darken them for better visibility
  // For very dark colors, lighten them
  const strokeColor = luminance > 0.7 ? adjustColor(color, -80) : 
                      luminance < 0.3 ? adjustColor(color, 80) : color;
  
  // Use accent color or off-white for background instead of gray
  // Create a light accent color by significantly lightening the primary color
  const accentRgb = {
    r: Math.min(255, rgb.r + 120),
    g: Math.min(255, rgb.g + 120),
    b: Math.min(255, rgb.b + 120)
  };
  // Use a soft off-white with a subtle accent tint
  const fillColor = `rgba(${Math.min(255, accentRgb.r)}, ${Math.min(255, accentRgb.g)}, ${Math.min(255, accentRgb.b)}, 0.35)`;

  return (
    <svg 
      width={size} 
      height={size} 
      viewBox="0 0 48 48" 
      fill="none" 
      xmlns="http://www.w3.org/2000/svg"
      style={{ display: 'block' }}
    >
      {/* Soccer ball - minimal and color adaptive */}
      <circle 
        cx="24" 
        cy="24" 
        r="20" 
        fill={fillColor}
        stroke={strokeColor} 
        strokeWidth="3"
        strokeLinecap="round"
      />
      
      {/* Pentagon in center (tall wide shell belly) - perfectly centered */}
      <path 
        d="M 24 13 L 33 19 L 30 31 L 18 31 L 15 19 Z" 
        fill="none" 
        stroke={strokeColor}
        strokeWidth="2.5" 
        strokeLinejoin="round"
        strokeLinecap="round"
      />
      
      {/* Top Right Hexagon */}
      <path 
        d="M 24 13 L 33 19 L 36 13 L 31 7 L 24 7 Z" 
        fill="none" 
        stroke={strokeColor}
        strokeWidth="2.2" 
        strokeLinejoin="round"
        strokeLinecap="round"
      />
      
      {/* Top Left Hexagon (mirrored) */}
      <path 
        d="M 24 13 L 15 19 L 12 13 L 17 7 L 24 7 Z" 
        fill="none" 
        stroke={strokeColor}
        strokeWidth="2.2" 
        strokeLinejoin="round"
        strokeLinecap="round"
      />
      
      {/* Right Side Hexagon */}
      <path 
        d="M 33 19 L 30 31 L 34 36 L 39 32 L 36 22 Z" 
        fill="none" 
        stroke={strokeColor}
        strokeWidth="2.2" 
        strokeLinejoin="round"
        strokeLinecap="round"
      />

      {/* Left Side Hexagon (mirrored) */}
      <path 
        d="M 15 19 L 18 31 L 14 36 L 9 32 L 12 22 Z" 
        fill="none" 
        stroke={strokeColor}
        strokeWidth="2.2" 
        strokeLinejoin="round"
        strokeLinecap="round"
      />

      {/* Bottom Hexagon (centered) */}
      <path 
        d="M 30 31 L 18 31 L 16 38 L 24 41 L 32 38 Z" 
        fill="none" 
        stroke={strokeColor}
        strokeWidth="2.2" 
        strokeLinejoin="round"
        strokeLinecap="round"
      />
    </svg>
  );
};

export default TurtleLogo;

