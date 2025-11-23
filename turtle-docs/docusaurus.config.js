// @ts-check
// Note: type annotations allow type checking and IDEs autocompletion

const lightCodeTheme = require('prism-react-renderer/themes/github');
const darkCodeTheme = require('prism-react-renderer/themes/dracula');

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Turtle RCM Documentation',
  tagline: 'AI-Powered Revenue Cycle Management for Behavioral Health',
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://turtlercm.org',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For production: /docs/ (deployed to GCS bucket under /docs path)
  // For local dev: Access at http://localhost:3000/docs/
  baseUrl: process.env.NODE_ENV === 'development' ? '/docs/index.html/' : '/docs/',
  trailingSlash: true,

  // GitHub pages deployment config.
  organizationName: 'ab1nash',
  projectName: 'pxyc',

  onBrokenLinks: 'warn',
  onBrokenMarkdownLinks: 'warn',
  
  // Disable the base URL warning banner
  noIndex: false,

  // Even if you don't use internalization, you can use this field to set useful
  // metadata like html lang. For example, if your site is Chinese, you may want
  // to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          routeBasePath: '/', // Serve docs at /docs/ (root of /docs baseUrl)
          editUrl: undefined, // Disable edit links
        },
        blog: false, // Disable blog
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // Replace with your project's social card
      image: 'img/docusaurus-social-card.jpg',
      colorMode: {
        defaultMode: 'light',
        disableSwitch: false,
        respectPrefersColorScheme: true,
      },
      navbar: {
        title: 'Turtle RCM',
        hideOnScroll: false,
        logo: {
          alt: 'Turtle RCM Logo',
          src: 'img/turtle-hero.svg',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'docsSidebar',
            position: 'left',
            label: 'Documentation',
          },
          {
            href: 'https://discord.gg/SwE7zq8fbF',
            label: '💬 Discord',
            position: 'right',
          },
          {
            type: 'custom-backToApp',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: '🐠 Documentation',
            items: [
              {
                label: 'Getting Started',
                to: 'getting-started',
              },
              {
                label: 'Security & HIPAA',
                to: 'security',
              },
              {
                label: 'FAQ',
                to: 'faq',
              },
            ],
          },
          {
            title: '🐙 Community',
            items: [
              {
                label: 'Discord',
                href: 'https://discord.gg/SwE7zq8fbF',
              },
              {
                label: 'GitHub',
                href: 'https://github.com/ab1nash',
              },
            ],
          },
          {
            title: '⭐ More',
            items: [
              {
                label: 'Back to Application',
                href: '/',
              },
              {
                label: 'Troubleshooting',
                to: 'troubleshooting',
              },
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} Turtle RCM.`,
      },
      prism: {
        theme: lightCodeTheme,
        darkTheme: darkCodeTheme,
      },
    }),
};

module.exports = config;
