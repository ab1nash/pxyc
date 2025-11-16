# Theme System Documentation

## Overview

The Turtle RCM frontend now includes a comprehensive theme system that allows for consistent styling across the login page and internal pages, with the ability for admin users to customize the color scheme.

## Features

### 🎨 Consistent Theming
- **Unified Design**: Login page and internal pages now share the same beautiful gradient theme
- **Fade Color Schemes**: Beautiful gradient backgrounds and hover effects throughout
- **Material-UI Integration**: Seamless integration with Material-UI components

### 🎛️ Color Customization
- **Admin Color Selector**: Admins can change the theme color using the palette icon in the top navigation
- **Preset Colors**: 6 beautiful predefined color schemes (Blue, Green, Purple, Pink, Orange, Teal)
- **Custom Colors**: Full color picker support for any custom color
- **Persistent Settings**: Theme preferences are saved in localStorage

### 🎯 Theme Components

#### Color Schemes Available:
1. **Blue** (Default) - `#667eea` to `#764ba2`
2. **Green** - `#10b981` to `#059669`
3. **Purple** - `#8b5cf6` to `#7c3aed`
4. **Pink** - `#ec4899` to `#db2777`
5. **Orange** - `#f59e0b` to `#d97706`
6. **Teal** - `#14b8a6` to `#0d9488`

#### Custom Color Generation:
- Automatically generates complementary secondary colors
- Creates beautiful gradients from any primary color
- Maintains accessibility and visual harmony

## Technical Implementation

### Theme Context (`/src/contexts/ThemeContext.jsx`)
- Manages theme state and color schemes
- Provides theme switching functionality
- Handles localStorage persistence

### Color Selector (`/src/components/ColorSelector.jsx`)
- Admin-only component for theme customization
- Preset color buttons with visual previews
- Custom color picker with hex input
- Real-time theme updates

### CSS Variables Integration
- Global CSS variables for consistent theming
- Dynamic updates via `ThemeProvider` component
- Fallback values for better performance

### Material-UI Theme Integration
- Dynamic theme generation based on selected colors
- Component-level styling overrides
- Consistent button, card, and app bar styling

## Usage

### For Developers
```jsx
import { useTheme } from '../contexts/ThemeContext';

const MyComponent = () => {
  const { colors, changeColorScheme } = useTheme();
  
  return (
    <div style={{ background: colors.gradient }}>
      <button style={{ background: colors.primary }}>
        Themed Button
      </button>
    </div>
  );
};
```

### For Admins
1. Log in as an admin user
2. Look for the palette icon (🎨) in the top navigation bar
3. Click to open the color selector
4. Choose from preset colors or enter a custom hex color
5. Theme updates immediately across the entire application

## CSS Classes

### Global Theme Classes
- `.theme-card` - Consistent card styling
- `.theme-button` - Themed button styling
- `.theme-input` - Themed input field styling

### CSS Variables
- `--primary-color` - Main theme color
- `--secondary-color` - Secondary theme color
- `--gradient` - Main gradient background
- `--light-gradient` - Light gradient for subtle backgrounds
- `--background` - Main page background
- `--card-background` - Card background color
- `--text` - Primary text color
- `--text-secondary` - Secondary text color
- `--border` - Border color
- `--hover` - Hover state color
- `--selected` - Selected state color

## Benefits

1. **Consistent User Experience**: Same beautiful theme across login and internal pages
2. **Brand Customization**: Admins can match their clinic's brand colors
3. **Professional Appearance**: Modern gradient design with smooth animations
4. **Accessibility**: Maintains good contrast ratios and readability
5. **Performance**: Efficient CSS variable updates without full page reloads
6. **Maintainability**: Centralized theme management

## Future Enhancements

- Dark mode support
- Additional preset color schemes
- Font family customization
- Animation speed preferences
- Theme export/import functionality
