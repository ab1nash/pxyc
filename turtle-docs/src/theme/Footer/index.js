import React from 'react';
import Footer from '@theme-original/Footer';
import ViewCounter from '../../components/ViewCounter';

/**
 * Custom Footer wrapper that adds ViewCounter
 */
export default function FooterWrapper(props) {
  return (
    <>
      <Footer {...props} />
      <div style={{ 
        textAlign: 'center', 
        padding: '16px 0 24px',
        borderTop: '1px solid var(--ifm-toc-border-color)'
      }}>
        <ViewCounter />
      </div>
    </>
  );
}

