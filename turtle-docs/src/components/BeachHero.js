import React from 'react';
import Link from '@docusaurus/Link';

/**
 * Beach-themed Hero Component
 * Shows sun/moon based on theme
 */
function BeachHero() {
  const [isDark, setIsDark] = React.useState(false);

  React.useEffect(() => {
    const checkTheme = () => {
      const htmlElement = document.documentElement;
      setIsDark(htmlElement.getAttribute('data-theme') === 'dark');
    };

    checkTheme();

    const observer = new MutationObserver(checkTheme);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme'],
    });

    return () => observer.disconnect();
  }, []);

  return (
    <div
      style={{
        background: isDark
          ? 'linear-gradient(135deg, #0a1628 0%, #12263a 50%, #1b2d44 100%)'
          : 'linear-gradient(135deg, #2d7a5e 0%, #3d9a7e 50%, #4aa989 100%)',
        padding: '60px 20px',
        textAlign: 'center',
        position: 'relative',
        overflow: 'hidden',
        borderRadius: '0 0 30px 30px',
        marginBottom: '40px',
        boxShadow: isDark
          ? '0 10px 40px rgba(0, 0, 0, 0.5), 0 0 80px rgba(100, 216, 203, 0.1)'
          : '0 10px 40px rgba(0, 0, 0, 0.2)',
      }}
    >
      {/* Beach decoration */}
      <div
        style={{
          position: 'absolute',
          top: '20px',
          right: '10%',
          fontSize: '120px',
          opacity: 0.15,
          transform: 'rotate(-15deg)',
          filter: isDark ? 'drop-shadow(0 0 40px rgba(100, 216, 203, 0.4))' : 'none',
        }}
      >
        {isDark ? '🌙' : '☀️'}
      </div>

      {/* Waves decoration */}
      <div
        style={{
          position: 'absolute',
          bottom: '-10px',
          left: 0,
          right: 0,
          height: '40px',
          background: isDark
            ? 'radial-gradient(ellipse at bottom, rgba(100, 216, 203, 0.1) 0%, transparent 70%)'
            : 'radial-gradient(ellipse at bottom, rgba(255, 255, 255, 0.2) 0%, transparent 70%)',
        }}
      />

      <div style={{ position: 'relative', zIndex: 1 }}>
        <h1
          style={{
            fontSize: '3rem',
            fontWeight: 700,
            color: 'white',
            marginBottom: '20px',
            textShadow: isDark
              ? '0 0 20px rgba(100, 216, 203, 0.5), 0 2px 10px rgba(0, 0, 0, 0.3)'
              : '0 2px 10px rgba(0, 0, 0, 0.2)',
          }}
        >
          🐢 Turtle RCM Documentation
        </h1>
        <p
          style={{
            fontSize: '1.3rem',
            color: isDark ? '#b8d4e0' : 'rgba(255, 255, 255, 0.95)',
            marginBottom: '30px',
            maxWidth: '700px',
            margin: '0 auto 30px',
            textShadow: isDark ? 'none' : '0 1px 3px rgba(0, 0, 0, 0.2)',
          }}
        >
          AI-Powered Revenue Cycle Management for Behavioral Health
        </p>

        <div style={{ display: 'flex', gap: '15px', justifyContent: 'center', flexWrap: 'wrap' }}>
          <Link
            to="getting-started"
            style={{
              background: isDark
                ? 'linear-gradient(135deg, #64d8cb 0%, #4aa989 100%)'
                : 'white',
              color: isDark ? '#0a1628' : '#2d7a5e',
              padding: '12px 30px',
              borderRadius: '25px',
              fontWeight: 600,
              fontSize: '1.1rem',
              textDecoration: 'none',
              display: 'inline-block',
              boxShadow: isDark
                ? '0 4px 15px rgba(100, 216, 203, 0.3)'
                : '0 4px 15px rgba(0, 0, 0, 0.2)',
              transition: 'all 0.3s ease',
              border: 'none',
            }}
            onMouseEnter={(e) => {
              e.target.style.transform = 'translateY(-2px)';
              e.target.style.boxShadow = isDark
                ? '0 6px 20px rgba(100, 216, 203, 0.4)'
                : '0 6px 20px rgba(0, 0, 0, 0.3)';
            }}
            onMouseLeave={(e) => {
              e.target.style.transform = 'translateY(0)';
              e.target.style.boxShadow = isDark
                ? '0 4px 15px rgba(100, 216, 203, 0.3)'
                : '0 4px 15px rgba(0, 0, 0, 0.2)';
            }}
          >
            🚀 Get Started
          </Link>

          <a
            href="https://discord.gg/SwE7zq8fbF"
            target="_blank"
            rel="noopener noreferrer"
            style={{
              background: 'transparent',
              color: 'white',
              padding: '12px 30px',
              borderRadius: '25px',
              fontWeight: 600,
              fontSize: '1.1rem',
              textDecoration: 'none',
              display: 'inline-block',
              border: '2px solid rgba(255, 255, 255, 0.4)',
              transition: 'all 0.3s ease',
            }}
            onMouseEnter={(e) => {
              e.target.style.background = 'rgba(255, 255, 255, 0.1)';
              e.target.style.borderColor = 'white';
            }}
            onMouseLeave={(e) => {
              e.target.style.background = 'transparent';
              e.target.style.borderColor = 'rgba(255, 255, 255, 0.4)';
            }}
          >
            💬 Join Discord
          </a>
        </div>

        <div style={{ marginTop: '30px', fontSize: '0.9rem', color: isDark ? '#b8d4e0' : 'rgba(255, 255, 255, 0.85)' }}>
          {isDark ? '🌊 Enjoying the moonlit beach vibes?' : '🏖️ Welcome to the docs!'}
        </div>
      </div>
    </div>
  );
}

export default BeachHero;

