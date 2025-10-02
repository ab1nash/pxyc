# HIPAA Compliance Checklist

**IMPORTANT**: This checklist helps ensure your Pxyc deployment meets HIPAA requirements before displaying the HIPAA badge on the login page.

---

## Overview

HIPAA (Health Insurance Portability and Accountability Act) requires healthcare organizations and their business associates to implement safeguards to protect patient health information (PHI).

**Entity Type**: Business Associate (providing RCM services to covered entities)

---

## Phase 1: Technical Safeguards (Authentication System)

### ✅ Already Implemented

- [x] **Access Control** - JWT-based authentication with role-based access
- [x] **Unique User Identification** - Each user has unique username/email
- [x] **Automatic Logoff** - Tokens expire after 1 hour
- [x] **Encryption in Transit** - HTTPS for all connections (production)
- [x] **Audit Controls** - Failed login tracking and account lockout
- [x] **Data Isolation** - One database per clinic (no cross-clinic access)

### 🔜 To Implement (Phase 2)

- [ ] **Encryption at Rest** - Enable database encryption in Cloud SQL
- [ ] **Audit Logging to GCP** - Comprehensive logging of all PHI access
- [ ] **Multi-Factor Authentication** - Via Firebase/GCIP
- [ ] **Session Management** - Track and manage user sessions
- [ ] **Password Complexity** - Enforce strong password policies via Firebase

---

## Phase 2: Administrative Safeguards

### Required Documentation

- [ ] **HIPAA Policies and Procedures**
  - Privacy policy
  - Security policy
  - Breach notification procedures
  - Workforce training procedures
  - Sanction policy

- [ ] **Risk Assessment**
  - Identify all PHI data flows
  - Document potential vulnerabilities
  - Implement mitigation strategies
  - Annual review process

- [ ] **Business Associate Agreements (BAAs)**
  - Google Cloud Platform (for Cloud SQL, Cloud Run, etc.)
  - Any other third-party services handling PHI
  - Subcontractor agreements

- [ ] **Workforce Training**
  - Initial HIPAA training for all staff
  - Annual refresher training
  - Documentation of completion

- [ ] **Designated Privacy Officer**
  - Assign HIPAA privacy officer
  - Document responsibilities
  - Contact information available

- [ ] **Designated Security Officer**
  - Assign HIPAA security officer
  - Document responsibilities
  - May be same as privacy officer

### Incident Response

- [ ] **Breach Response Plan**
  - Incident detection procedures
  - Investigation procedures
  - Notification requirements (within 60 days)
  - Documentation requirements

- [ ] **Contingency Plan**
  - Data backup procedures (automated Cloud SQL backups)
  - Disaster recovery plan
  - Emergency mode operations

---

## Phase 3: Physical Safeguards

### Facility Access Controls

- [ ] **Server Security** (Cloud-based)
  - GCP account security (2FA for all admins)
  - Access logs for Cloud Console
  - Limited user access to production systems

- [ ] **Workstation Security**
  - Screen lock requirements (< 5 min idle)
  - Encryption on all devices
  - Antivirus software
  - Automatic updates enabled

- [ ] **Device and Media Controls**
  - Secure disposal of old devices
  - No PHI on removable media
  - Mobile device management (if applicable)

---

## Phase 4: Privacy Rule Compliance

### Patient Rights

- [ ] **Notice of Privacy Practices** (clinics must provide)
  - How PHI is used
  - Patient rights
  - Complaint procedures

- [ ] **Access to PHI**
  - Patients can request their records
  - 30-day response time
  - Reasonable cost for copies

- [ ] **Amendment Rights**
  - Patients can request amendments
  - Track amendment requests

- [ ] **Accounting of Disclosures**
  - Log when PHI is disclosed
  - Patients can request accounting

- [ ] **Minimum Necessary Rule**
  - Only access PHI needed for job function
  - Role-based access controls (already implemented)

---

## GCP-Specific Requirements

### Google Cloud Platform BAA

- [ ] **Sign BAA with Google**
  - Available at: https://cloud.google.com/terms/hipaa-baa
  - Requires having a valid payment method
  - Must be signed BEFORE storing PHI

### Cloud SQL Configuration

- [ ] **Enable Encryption at Rest**
  ```bash
  # Already enabled by default in Cloud SQL
  # Verify with:
  gcloud sql instances describe INSTANCE_NAME | grep diskEncryption
  ```

- [ ] **Enable Automated Backups**
  ```bash
  gcloud sql instances patch INSTANCE_NAME --backup
  ```

- [ ] **Enable High Availability**
  ```bash
  gcloud sql instances patch INSTANCE_NAME --availability-type REGIONAL
  ```

- [ ] **Enable Audit Logging**
  ```bash
  gcloud sql instances patch INSTANCE_NAME \
    --database-flags cloudsql.enable_pgaudit=on
  ```

### Cloud Run Configuration

- [ ] **Use Private Endpoints** (no public IP)
- [ ] **Enable VPC Connector** for internal traffic only
- [ ] **Set Minimum Instances** to 1 (avoid cold starts)
- [ ] **Configure HTTPS Only** (already in place)

### Cloud Logging

- [ ] **Enable Audit Logs**
  - Admin Activity logs (enabled by default)
  - Data Access logs (must enable)
  ```bash
  gcloud projects set-iam-policy PROJECT_ID policy.yaml
  ```

- [ ] **Set Log Retention**
  - 6 years minimum for HIPAA
  ```bash
  gcloud logging buckets update _Default \
    --location=global \
    --retention-days=2190
  ```

---

## Security Best Practices

### Network Security

- [ ] **Use VPC** for all internal communication
- [ ] **Cloud Armor** for DDoS protection
- [ ] **Cloud NAT** for controlled egress
- [ ] **Firewall Rules** to restrict access

### Identity & Access Management

- [ ] **Principle of Least Privilege**
  - Minimal permissions for each role
  - Regular access reviews

- [ ] **2FA/MFA Required**
  - All GCP admin accounts
  - All application admin users (Phase 2)

- [ ] **Service Account Keys**
  - Rotate every 90 days
  - Store in Secret Manager, not code

### Monitoring & Alerting

- [ ] **Set Up Alerts**
  - Failed login attempts > 5
  - Database connection failures
  - Unusual data access patterns
  - High error rates

- [ ] **Regular Security Scans**
  - Vulnerability scanning
  - Dependency updates
  - Penetration testing (annually)

---

## Compliance Verification

### Annual Requirements

- [ ] **Risk Assessment** - Review and update annually
- [ ] **Security Review** - Test security controls
- [ ] **Workforce Training** - Annual refresher
- [ ] **Policy Review** - Update policies as needed
- [ ] **BAA Review** - Ensure all BAAs current

### Continuous Monitoring

- [ ] **Audit Logs** - Review weekly
- [ ] **Access Reviews** - Quarterly
- [ ] **Backup Testing** - Monthly
- [ ] **Incident Drills** - Bi-annually

---

## Before Displaying HIPAA Badge

### Minimum Requirements Checklist

Only display the HIPAA compliance badge when ALL of the following are complete:

#### Technical (Must Have)
- [ ] All data encrypted in transit (HTTPS)
- [ ] All data encrypted at rest (Cloud SQL encryption)
- [ ] User authentication with access controls (✅ implemented)
- [ ] Audit logging enabled and retained 6 years
- [ ] Automated backups configured and tested
- [ ] High availability configured (regional)

#### Administrative (Must Have)
- [ ] BAA signed with Google Cloud
- [ ] BAAs with all other vendors handling PHI
- [ ] HIPAA policies documented
- [ ] Risk assessment completed
- [ ] Privacy and Security officers designated
- [ ] Workforce trained on HIPAA

#### Physical (Must Have)
- [ ] GCP admin accounts secured with 2FA
- [ ] Workstation security policies in place
- [ ] Device encryption enforced

#### Operational (Must Have)
- [ ] Incident response plan documented
- [ ] Breach notification procedures in place
- [ ] Disaster recovery tested
- [ ] Audit logs monitored

---

## Resources

### Official HIPAA Resources
- [HHS HIPAA Website](https://www.hhs.gov/hipaa/index.html)
- [HIPAA Security Rule](https://www.hhs.gov/hipaa/for-professionals/security/index.html)
- [HIPAA Privacy Rule](https://www.hhs.gov/hipaa/for-professionals/privacy/index.html)
- [Breach Notification Rule](https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html)

### Google Cloud HIPAA Resources
- [GCP HIPAA Compliance](https://cloud.google.com/security/compliance/hipaa)
- [GCP BAA](https://cloud.google.com/terms/hipaa-baa)
- [GCP Security Best Practices](https://cloud.google.com/security/best-practices)

### Training Resources
- [HIPAA Training](https://www.hipaatraining.com/)
- [HealthIT.gov HIPAA Resources](https://www.healthit.gov/topic/privacy-security-and-hipaa)

---

## Penalties for Non-Compliance

### HIPAA Violation Tiers

| Tier | Knowledge | Fine per Violation | Annual Maximum |
|------|-----------|-------------------|----------------|
| 1 | Unaware | $100 - $50,000 | $1.5M |
| 2 | Reasonable cause | $1,000 - $50,000 | $1.5M |
| 3 | Willful neglect (corrected) | $10,000 - $50,000 | $1.5M |
| 4 | Willful neglect (not corrected) | $50,000 | $1.5M |

**Criminal Penalties** can include:
- Up to 1 year in prison for wrongful disclosure
- Up to 5 years for obtaining PHI under false pretenses
- Up to 10 years for obtaining PHI with intent to sell

---

## Getting Help

### Recommended Approach

1. **Phase 1 (Now)**: Implement technical safeguards (mostly done)
2. **Phase 2 (Next 2 months)**: Complete administrative safeguards
3. **Phase 3 (Before production)**: Get professional HIPAA audit
4. **Phase 4 (Ongoing)**: Maintain compliance with regular reviews

### Consider Hiring

- **HIPAA Compliance Consultant** - For initial setup and audit
- **Healthcare Attorney** - For policy review and BAAs
- **Security Auditor** - For penetration testing and vulnerability assessment

### Budget Estimate

- HIPAA Consultant: $2,000 - $5,000 (one-time)
- Attorney Review: $1,000 - $3,000 (one-time)
- Security Audit: $3,000 - $10,000 (annual)
- Compliance Software: $200 - $500/month (optional)

---

## Quick Reference

### To Remove HIPAA Badge (Temporarily)

If you need to hide the badge until compliance is complete:

```jsx
// In frontend/src/pages/Login.jsx
// Comment out or remove the hipaa-badge div:

{/* 
<div className="hipaa-badge">
  ... badge code ...
</div>
*/}
```

### To Enable Badge (After Compliance)

1. ✅ Complete ALL items in "Before Displaying HIPAA Badge" section
2. ✅ Get sign-off from legal/compliance team
3. ✅ Document completion date and responsible parties
4. ✅ Ensure badge is visible in login page (already implemented)

---

**Last Updated**: October 2, 2025  
**Next Review**: Quarterly (or when significant changes occur)  

**Questions?** Consult with a HIPAA compliance professional before making claims about compliance status.

