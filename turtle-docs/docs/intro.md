# Turtle RCM Documentation

> **Behavioral Health EHR with Integrated Revenue Cycle Management**

---

Welcome to Turtle RCM - a comprehensive platform designed specifically for behavioral health clinics, combining electronic health records (EHR) with automated revenue cycle management (RCM).

---

## Abstract

Turtle RCM is a comprehensive platform designed for behavioral health clinics to address critical operational challenges: reducing claim denial rates, automating clinical documentation, ensuring HIPAA compliance with complete clinic data isolation, and streamlining prior authorization workflows. The platform combines AI-assisted tools for session coding and documentation with human oversight requirements, helping clinics recover lost revenue while maintaining compliance and clinical quality.

**Quick navigation:**
- New to Turtle RCM? Start with [Getting Started →](getting-started.md)
- Learn how we solve industry challenges: [Problems We Solve →](problems-we-solve.md)
- Understand our AI features and transparency: [AI Features →](ai-features.md)
- Security and compliance details: [Security & Compliance →](security.md)

---

## What is Turtle RCM?

Turtle RCM is an all-in-one platform that helps behavioral health clinics:

- **Manage patient records** efficiently and securely
- **Schedule appointments** and track sessions
- **Document clinical encounters** with AI-assisted tools
- **Code sessions** automatically using CPT/ICD-10
- **Submit insurance claims** with automated pre-authorization
- **Track revenue** and reduce claim denials

> **Want to know how Turtle RCM solves specific challenges?** See our detailed [Problems We Solve](problems-we-solve.md) guide covering revenue leakage, documentation burden, compliance requirements, and more.

---

## Why Turtle RCM Was Created

Behavioral health providers face unique challenges:
- **80% claim denial rates** in some practices
- **Only 11.7% of denials appealed** (despite 80% success rate when appealed)
- **5-10% revenue lost** to coding errors
- **15-20 minutes per session** spent on documentation
- **30-60 minutes per prior authorization** request

**These problems cost practices hundreds of thousands in lost revenue annually.**

**[See detailed breakdown →](problems-we-solve.md)** of how Turtle RCM solves each challenge with specific examples and ROI projections.

---

## Key Features

### Patient Management
Comprehensive patient intake, demographics, and insurance information management with HIPAA-compliant data storage.

### Scheduling
Intuitive appointment scheduling with provider availability management and automated reminders.

### Clinical Documentation
AI-powered documentation engine with:
- **Speech-to-text** transcription for clinical notes
- **Structured assessments** (PHQ-9, GAD-7, etc.)
- **AI-assisted coding** suggestions

> [!NOTE|label:AI Usage]
> **Where We Use AI:** Speech transcription uses Google Cloud Speech-to-Text. All audio data is processed securely and never stored. AI suggestions for CPT codes are based on session content but always require clinician review and approval.

### Session Coding
Automated CPT code selection based on:
- Session duration
- Clinical complexity
- Diagnosis codes (ICD-10)
- Interactive complexity factors

> [!WARNING|label:AI Disclaimer]
> **Human Oversight Required:** All AI-generated code suggestions must be reviewed and approved by qualified billing staff. The system provides recommendations to assist, not replace, professional judgment.

### Claims & Prior Authorization
Automated claim generation with:
- **FHIR-compliant** data exchange
- **Da Vinci Prior Authorization Support (PAS)** integration
- **Real-time eligibility** checking
- **Automated denial** management

<div class="technical-feat">
<strong>Technical Achievement: FHIR & HIPAA Compliance</strong><br/><br/>

Turtle RCM implements the <strong>HL7 FHIR R4</strong> standard and follows the <strong>Da Vinci Burden Reduction</strong> implementation guides:
<ul>
<li><strong>Coverage Requirements Discovery (CRD)</strong> - Automatically checks if prior auth is needed</li>
<li><strong>Documentation Templates & Rules (DTR)</strong> - Pre-fills forms with clinical data</li>
<li><strong>Prior Authorization Support (PAS)</strong> - Submits authorization requests electronically</li>
</ul>

All patient data is stored with <strong>complete clinic isolation</strong> - each clinic has its own dedicated database with no data cross-contamination possible.
</div>

---

## Security & Compliance

### HIPAA Compliance

Turtle RCM is built from the ground up with HIPAA compliance:

- **One database per clinic** - Complete data isolation
- **Encrypted data storage** and transmission
- **Audit logging** of all data access
- **Role-based access control** (RBAC)
- **Automatic session timeout** and re-authentication

<div class="technical-feat">
<strong>🛡️ Technical Achievement: Data Safe Harbor</strong><br/><br/>

Our <strong>Data Safe Harbor</strong> module ensures that when AI models need to be trained, all Protected Health Information (PHI) is properly de-identified according to <strong>HIPAA Safe Harbor rules</strong>:

<ul>
<li>Removes all 18 HIPAA-defined identifiers</li>
<li>Tokenizes patient names and locations</li>
<li>Anonymizes before any AI training</li>
<li>Maintains complete isolation between production and training data</li>
</ul>

<strong>Your clinical data is never used for AI training without proper de-identification.</strong>
</div>

### 42 CFR Part 2 Compliance

For substance use disorder (SUD) records:
- **Enhanced consent** management
- **Stricter access** controls
- **Automatic flagging** of SUD records
- **Audit trail** for all access

---

## AI Transparency

We believe in being completely transparent about how AI is used in Turtle RCM:

### Where AI Helps

1. **Speech-to-Text Transcription**
   - Service: Google Cloud Speech-to-Text (Medical Dictation model)
   - Purpose: Convert clinical dictation to text
   - Data handling: Processed in real-time, never stored by Google
   - Human oversight: Clinician reviews and edits all transcriptions

2. **CPT Code Suggestions**
   - Service: Custom ML model (Vertex AI)
   - Purpose: Suggest appropriate billing codes
   - Data handling: Uses de-identified training data only
   - Human oversight: **Always requires biller approval** before submission

3. **Claim Denial Prediction**
   - Service: Custom ML model (XGBoost)
   - Purpose: Flag high-risk claims before submission
   - Data handling: Uses de-identified historical claim data
   - Human oversight: Provides warnings only, staff makes final decision

4. **Appeals Letter Generation**
   - Service: Google Gemini/MedLM
   - Purpose: Draft appeal letters for denied claims
   - Data handling: Uses current claim data only
   - Human oversight: **Always reviewed and edited** before sending

<div class="ai-notice">
<strong>🎯 Our AI Philosophy</strong><br/><br/>

<strong>AI augments, never replaces, clinical and billing judgment.</strong>

<ul>
<li>✅ All AI outputs require human review</li>
<li>✅ You can always override AI suggestions</li>
<li>✅ Your feedback improves the system</li>
<li>✅ You maintain full control</li>
</ul>
</div>

### Where AI is NOT Used

- ❌ Clinical decision making
- ❌ Diagnosis determination
- ❌ Treatment planning
- ❌ Automatic claim submission (always requires approval)
- ❌ Access control decisions

---

## Documentation Sections

Explore the documentation:

- **[Getting Started](getting-started.md)** - Set up and login guide
- **[Patient Management](patient-management.md)** - Intake and demographics
- **[Clinical Documentation](clinical-docs.md)** - Session notes and assessments
- **[Billing & Claims](billing-claims.md)** - Claims, coding, and prior auth
- **[Security & Compliance](security.md)** - HIPAA, data protection, and audit logs
- **[AI Features](ai-features.md)** - Detailed AI usage and disclaimers
- **[Admin Guide](admin-guide.md)** - User management and system configuration
- **[FAQ](faq.md)** - Common questions and answers

---

## Support

Need help? Contact your clinic administrator or refer to the [FAQ](faq.md) section.

---

<div class="ai-notice">
<strong>💡 Need Help?</strong><br/><br/>

For questions, support, or feedback:<br/>
💬 <strong>Join our Discord community</strong> (primary forum): <a href="https://discord.gg/SwE7zq8fbF" target="_blank">discord.gg/SwE7zq8fbF</a><br/>
🐙 <strong>GitHub</strong>: <a href="https://github.com/ab1nash" target="_blank">@ab1nash</a><br/>
💡 <strong>Submit feedback</strong> through the platform's feedback button
</div>

<div class="disclaimer">
<strong>⚠️ Important Notice</strong><br/><br/>

This documentation is <strong>proprietary and confidential</strong>. It is intended solely for authorized users of the Turtle RCM platform. Unauthorized access, use, or distribution is strictly prohibited.

<strong>For authorized clinic users only.</strong>
</div>

<div class="disclaimer">
<strong>📊 Data Disclaimer</strong><br/><br/>

All facts, figures, and percentages mentioned in this documentation are based on <strong>internal business research</strong> and industry analysis. These statistics are provided for informational purposes and may vary based on individual clinic circumstances, geographic location, payer mix, and other factors.
</div>

---

<small>Last updated: November 2025 | Version 1.0 (Beta)</small>

