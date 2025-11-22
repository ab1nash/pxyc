/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */

// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  // Main documentation sidebar
  docsSidebar: [
    'intro',
    {
      type: 'category',
      label: '1. About Turtle RCM',
      collapsed: false,
      items: ['problems-we-solve'],
    },
    {
      type: 'category',
      label: '2. Getting Started',
      collapsed: true,
      items: ['getting-started'],
    },
    {
      type: 'category',
      label: '3. Core Features',
      collapsed: false,
      items: [
        'patient-management',
        'scheduling',
        'clinical-docs',
        'session-coding',
        'billing-claims',
      ],
    },
    {
      type: 'category',
      label: '4. AI Usage',
      collapsed: true,
      items: ['ai-features'],
    },
    {
      type: 'category',
      label: '5. Security & Compliance',
      collapsed: true,
      items: ['security'],
    },
    {
      type: 'category',
      label: '6. Administration',
      collapsed: true,
      items: ['admin-guide'],
    },
    {
      type: 'category',
      label: '7. Help & Support',
      collapsed: false,
      items: ['faq', 'troubleshooting'],
    },
  ],
};

module.exports = sidebars;
