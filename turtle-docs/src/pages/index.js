import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '20px', marginBottom: '16px' }}>
          <img 
            src="/docs/img/turtle-hero.svg" 
            alt="Turtle RCM Logo" 
            style={{ width: '64px', height: '64px' }}
          />
          <h1 className="hero__title" style={{ margin: 0 }}>Turtle RCM</h1>
        </div>
        <p className="hero__subtitle" style={{ fontSize: '1.3rem', maxWidth: '700px', margin: '0 auto 32px' }}>
          AI-Powered Revenue Cycle Management for Behavioral Health
        </p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/getting-started"
            style={{ marginRight: '16px' }}>
            Get Started
          </Link>
          <Link
            className="button button--secondary button--lg"
            to="https://discord.gg/SwE7zq8fbF"
            target="_blank"
            rel="noopener noreferrer">
            Join Discord
          </Link>
        </div>
      </div>
    </header>
  );
}

const ProblemList = [
  {
    icon: 'img/problem-claims.svg',
    title: 'Manual Claims Processing',
    problem: 'Claims take 45+ minutes each and $25-$117 to rework when denied',
    solution: 'AI-assisted claim generation with automatic validation and error detection',
  },
  {
    icon: 'img/problem-authorization.svg',
    title: 'Authorization Delays',
    problem: 'Only 11.7% of denied prior authorizations are appealed, losing significant revenue',
    solution: 'Automated pre-auth tracking with state-specific billing rules and payer requirements',
  },
  {
    icon: 'img/problem-billing.svg',
    title: 'Billing Rules Complexity',
    problem: 'Each state, payer, and service type has different billing rules—impossible to track manually',
    solution: 'AI-powered rules engine with 50-state payer policy database and real-time compliance checks',
  },
  {
    icon: 'img/problem-coding.svg',
    title: 'Complex Coding Challenges',
    problem: '5-10% of annual revenue lost to coding mistakes. Time-based CPT codes require exact minute tracking',
    solution: 'AI analyzes session duration, complexity factors, and assessment scores to suggest appropriate CPT and ICD-10 codes',
  },
];

function Problem({icon, title, problem, solution}) {
  return (
    <div className={clsx('col col--6')} style={{ marginBottom: '24px' }}>
      <div className="card" style={{ height: '100%', padding: '20px' }}>
        <div style={{ marginBottom: '16px' }}>
          <img src={icon} alt={title} style={{ width: '48px', height: '48px' }} />
        </div>
        <h3>{title}</h3>
        <p style={{ color: 'var(--ifm-color-emphasis-700)', fontSize: '0.95rem', marginBottom: '12px' }}>
          <strong>Problem:</strong> {problem}
        </p>
        <p style={{ color: 'var(--ifm-color-primary)', fontSize: '0.95rem' }}>
          <strong>Solution:</strong> {solution}
        </p>
      </div>
    </div>
  );
}

function ProblemsSection() {
  return (
    <section className="wave-effect" style={{ padding: '48px 0', background: 'var(--ifm-background-surface-color)' }}>
      <div className="container">
        <div style={{ textAlign: 'center', marginBottom: '48px' }}>
          <h2 style={{ fontSize: '2.5rem', marginBottom: '16px' }}>Problems We Solve</h2>
          <p style={{ fontSize: '1.1rem', color: 'var(--ifm-color-emphasis-700)', maxWidth: '800px', margin: '0 auto' }}>
            Behavioral health providers face unique challenges that traditional EHR and billing systems don't address.
            <br/>
            <strong>Turtle RCM was built specifically to solve these problems.</strong>
          </p>
        </div>
        <div className="row">
          {ProblemList.map((props, idx) => (
            <Problem key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}

function ContactSection() {
  return (
    <section className="wave-effect" style={{ 
      padding: '48px 0', 
      background: 'var(--ifm-background-surface-color)',
      borderTop: '1px solid var(--ifm-toc-border-color)'
    }}>
      <div className="container">
        <div style={{ textAlign: 'center', maxWidth: '700px', margin: '0 auto' }}>
          <h2 style={{ fontSize: '2rem', marginBottom: '24px' }}>Get In Touch</h2>
          <p style={{ fontSize: '1.1rem', marginBottom: '32px', color: 'var(--ifm-color-emphasis-700)' }}>
            We're actively developing TurtleRCM with input from behavioral health professionals.
            <br/>
            Test the platform, explore features, and help shape the future of behavioral health RCM.
          </p>
          <div style={{ display: 'flex', gap: '16px', justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link
              className="button button--primary button--lg"
              to="https://discord.gg/SwE7zq8fbF"
              target="_blank"
              rel="noopener noreferrer">
              Discord (Primary Forum)
            </Link>
            <Link
              className="button button--outline button--primary button--lg"
              to="https://github.com/ab1nash"
              target="_blank"
              rel="noopener noreferrer">
              GitHub (@ab1nash)
            </Link>
            <Link
              className="button button--outline button--primary button--lg"
              to="/docs/getting-started">
              Documentation
            </Link>
          </div>
          <div className="status-box" style={{ marginTop: '32px', padding: '20px', borderRadius: '12px' }}>
            <p style={{ margin: 0, fontSize: '0.95rem', lineHeight: '1.6' }}>
              <strong>Platform Status:</strong> In active development with input from behavioral health professionals.
              <br/>
              <strong>HIPAA Compliance:</strong> All technical safeguards are implemented and operational. Formal third-party audit pending.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title="Home"
      description="AI-Powered Revenue Cycle Management for Behavioral Health Providers">
      <HomepageHeader />
      <main>
        <ProblemsSection />
        <ContactSection />
      </main>
    </Layout>
  );
}

