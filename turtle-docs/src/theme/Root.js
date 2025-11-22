import React from 'react';
import BeachHero from '../components/BeachHero';
import { useLocation } from '@docusaurus/router';

/**
 * Root wrapper for Docusaurus
 * This component wraps the entire app and persists across page navigations
 */
export default function Root({children}) {
  const location = useLocation();
  // Show BeachHero on docs pages, not on the home landing page
  const isDocsPage = location.pathname.startsWith('/docs/docs');

  return (
    <>
      {isDocsPage && <BeachHero />}
      {children}
    </>
  );
}

