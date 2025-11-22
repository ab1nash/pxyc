import React, { useState, useEffect } from 'react';

/**
 * View Counter Component for Docusaurus
 * Displays cached documentation view statistics
 * Tracks page views via backend API with caching
 */

const CACHE_KEY = 'docs_analytics_cache';
const CACHE_DURATION = 10 * 60 * 1000; // 10 minutes cache duration
const PAGE_VIEW_TRACKED_KEY = 'page_view_tracked_session';

function ViewCounter() {
  const [stats, setStats] = useState({
    total_views: 0,
    views_today: 0,
    unique_visitors_30d: 0,
  });
  const [loading, setLoading] = useState(true);
  // IMPORTANT: All hooks must be declared BEFORE any conditional returns
  const [isDark, setIsDark] = useState(false);

  // Track current page view (once per session)
  useEffect(() => {
    const trackPageView = async () => {
      // Check if we've already tracked a page view this session
      const sessionTracked = sessionStorage.getItem(PAGE_VIEW_TRACKED_KEY);
      if (sessionTracked) {
        return; // Already tracked this session
      }

      try {
        const pagePath = window.location.pathname.replace('/docs/', '/');
        const referrer = document.referrer;

        const response = await fetch('/api/v1/docs/analytics/page-view', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            page_path: pagePath,
            referrer: referrer || null,
          }),
        });

        if (response.ok) {
          // Mark as tracked for this session
          sessionStorage.setItem(PAGE_VIEW_TRACKED_KEY, 'true');
        }
      } catch (error) {
        console.error('Failed to track page view:', error);
      }
    };

    trackPageView();
  }, []);

  // Fetch analytics stats with caching (once per session)
  useEffect(() => {
    const fetchStats = async () => {
      try {
        // Check cache first
        const cached = localStorage.getItem(CACHE_KEY);
        if (cached) {
          const { data, timestamp } = JSON.parse(cached);
          const age = Date.now() - timestamp;
          
          if (age < CACHE_DURATION) {
            // Use cached data (fresh enough)
            setStats(data);
            setLoading(false);
            return;
          }
        }

        // Cache is stale or doesn't exist, fetch fresh data
        const response = await fetch('/api/v1/docs/analytics/stats');
        if (response.ok) {
          const data = await response.json();
          setStats(data);
          
          // Update cache for next session
          localStorage.setItem(CACHE_KEY, JSON.stringify({
            data,
            timestamp: Date.now()
          }));
        } else {
          // If API fails, still use stale cache if available
          if (cached) {
            const { data } = JSON.parse(cached);
            setStats(data);
          }
        }
      } catch (error) {
        console.error('Failed to fetch analytics:', error);
        // Use stale cache on error
        const cached = localStorage.getItem(CACHE_KEY);
        if (cached) {
          const { data } = JSON.parse(cached);
          setStats(data);
        }
      } finally {
        setLoading(false);
      }
    };

    // Fetch once on mount - no periodic refresh during session
    fetchStats();
  }, []);

  // Check if dark mode is active
  useEffect(() => {
    // Check initial theme
    const checkTheme = () => {
      const htmlElement = document.documentElement;
      setIsDark(htmlElement.getAttribute('data-theme') === 'dark');
    };

    checkTheme();

    // Listen for theme changes
    const observer = new MutationObserver(checkTheme);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme'],
    });

    return () => observer.disconnect();
  }, []);

  // Now it's safe to return early
  if (loading) {
    return null; // Don't show anything while loading
  }

  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '8px',
        padding: '6px 12px',
        borderRadius: '8px',
        background: 'transparent',
        border: isDark
          ? '1px solid rgba(100, 216, 203, 0.3)'
          : '1px solid rgba(45, 122, 94, 0.3)',
        color: isDark ? '#b8d4e0' : '#2d7a5e',
        fontSize: '12px',
        fontWeight: 500,
        transition: 'all 0.3s ease',
      }}
    >
      <span style={{ 
        fontSize: '16px',
        filter: isDark ? 'drop-shadow(0 0 4px rgba(100, 216, 203, 0.4))' : 'none'
      }}>
        {isDark ? '🌊' : '🐢'}
      </span>
      <div style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
        <span style={{ fontWeight: 600 }}>
          {stats.total_views.toLocaleString()}
        </span>
        <span style={{ opacity: 0.7, fontSize: '11px' }}>
          views
        </span>
        <span style={{ opacity: 0.5 }}>•</span>
        <span style={{ opacity: 0.7, fontSize: '11px' }}>
          {stats.views_today} today
        </span>
      </div>
    </div>
  );
}

export default ViewCounter;

