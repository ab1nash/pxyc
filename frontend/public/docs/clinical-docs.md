# Clinical Documentation

> **AI-assisted session documentation with structured assessments**

---

## Overview

Turtle RCM's clinical documentation engine combines:
- **Speech-to-text** transcription for narrative notes
- **Structured assessments** (PHQ-9, GAD-7, etc.)
- **Automated session tracking** (duration, complexity)
- **AI coding suggestions** based on content

**Goal:** Reduce documentation time from 15-20 minutes to 5-10 minutes per session while improving quality.

---

## Starting a New Session Note

### From Appointments

1. Go to **"Appointments"**
2. Find completed appointment
3. Click **"Document Session"** button
4. Documentation dialog opens with session details pre-filled

### From Session Coding

1. Go to **"Session Coding"**
2. Select patient
3. Select session date
4. Click **"Add Documentation"**
5. Complete all tabs

---

## Documentation Tabs

### 1. Notes Tab

**Chief Complaint:**
- Why patient came today
- In patient's own words
- Brief (1-2 sentences)

**Subjective:**
- Patient's report of symptoms
- Changes since last session
- Current stressors

**Objective:**
- Your clinical observations
- Mental status exam
- Behavioral observations

**Assessment:**
- Clinical impressions
- Progress toward goals
- Response to treatment

**Plan:**
- Interventions used this session
- Homework assigned
- Changes to treatment plan
- Next session plans

<div class="ai-notice">
<strong>🎤 AI Speech-to-Text</strong><br><br>

<strong>How to use:</strong>
<ol>
<li>Click microphone icon in any text field</li>
<li>Allow microphone access if prompted</li>
<li>Speak naturally - AI understands medical terminology</li>
<li>Say "new paragraph" or "period" for formatting</li>
<li>Click stop when finished</li>
<li><strong>Review and edit transcription</strong></li>
<li>Save</li>
</ol>

<strong>Voice commands:</strong>
<ul>
<li>"Chief complaint" - Switches to that field</li>
<li>"New paragraph" - Starts new paragraph</li>
<li>"Period" or "comma" - Punctuation</li>
</ul>

<strong>Privacy:</strong> Audio processed in real-time via Google Cloud Healthcare API. Never stored. Encrypted in transit. HIPAA-compliant BAA with Google.
</div>

### 2. Mental Status Exam Tab

**Standard MSE Components:**
- Appearance
- Behavior
- Speech
- Mood
- Affect
- Thought process
- Thought content
- Perception
- Cognition
- Insight
- Judgment

**Structured Options:**
- Dropdown menus for common findings
- Free text for details
- Can use speech-to-text for elaboration

### 3. Assessment Tab

**Structured Assessment Tools:**
- **PHQ-9** (Depression)
- **GAD-7** (Anxiety)
- **AUDIT-C** (Alcohol use)
- **DAST-10** (Drug use)
- **PCL-5** (PTSD)
- **MDQ** (Mood disorders)
- **Custom assessments** (admin can add)

**Scoring:**
- Automatic calculation
- Severity interpretation
- Comparison to previous scores
- Graphical trends

**AI Benefits:**
- Scores automatically included in coding suggestions
- Used to justify medical necessity
- Tracked over time for outcomes reporting

### 4. Risk Assessment Tab

**Suicide Risk:**
- Ideation (none/passive/active)
- Plan (yes/no)
- Means (yes/no)
- Intent (yes/no)
- Protective factors
- Safety plan

**Violence Risk:**
- Homicidal ideation
- Target identified
- Plan or means
- Immediate intervention needed

**Required Actions:**
- High risk triggers immediate alerts
- Safety plan must be documented
- Level of care assessment
- May require crisis intervention coding

<div class="disclaimer">
<strong>⚠️ Critical: Risk Assessment</strong><br><br>

<strong>High-risk patients require immediate action:</strong>
<ul>
<li>Safety plan creation/review</li>
<li>Emergency contact notification (with consent)</li>
<li>Possible hospitalization</li>
<li>Crisis hotline numbers provided</li>
<li>Follow-up within 24-48 hours</li>
</ul>

<strong>System alerts admins of high-risk assessments.</strong> But clinical judgment is paramount. Call emergency services if immediate danger.
</div>

### 5. Treatment Tab

**Current Treatment Plan:**
- Goals (short-term and long-term)
- Objectives (measurable)
- Interventions (what you'll do)
- Frequency of sessions
- Target completion date

**Session Interventions:**
- What techniques were used this session
- CBT, DBT, motivational interviewing, etc.
- Psychoeducation provided
- Skills taught

**Progress Notes:**
- Progress toward each goal
- Changes in symptoms
- Response to interventions
- Barriers to progress

### 6. Interventions Tab

**Select from library:**
- Cognitive restructuring
- Behavioral activation
- Exposure therapy
- Mindfulness training
- Crisis intervention
- Family therapy
- Group therapy

**Custom interventions:**
- Add your own
- Clinic-wide library
- Tagged and searchable

### 7. Codes Tab

**Automatically Suggested:**
- CPT code (based on duration + complexity)
- ICD-10 codes (from assessment/diagnosis)
- Modifiers (crisis, interactive complexity)

<div class="ai-notice">
<strong>💊 AI Code Suggestions</strong><br><br>

<strong>How AI selects codes:</strong>
<ol>
<li><strong>Session duration:</strong> Exact minutes from start/end times</li>
<li><strong>Complexity factors:</strong>
   <ul>
   <li>Crisis intervention documented?</li>
   <li>Interactive complexity (physical/emotional impairments)?</li>
   <li>Family members present?</li>
   <li>Multiple diagnoses addressed?</li>
   </ul>
</li>
<li><strong>Assessment scores:</strong> PHQ-9, GAD-7 severity levels</li>
<li><strong>Risk factors:</strong> Suicide/violence risk documented</li>
<li><strong>Diagnosis match:</strong> ICD-10 aligns with procedure</li>
</ol>

<strong>Example:</strong>
"Suggested CPT 90837 (53-89 minutes psychotherapy) - Based on 55-minute session, GAD-7 score of 16 (severe anxiety), and documentation of crisis intervention techniques for panic attacks."

<strong>Always review and approve before saving.</strong>
</div>

**Review and Override:**
- View AI suggestion with reasoning
- Accept with one click
- Or select different code from dropdown
- System learns from your corrections

---

## Session Duration & Timing

### Automatic Tracking

**Start time:**
- Recorded when you open documentation
- Or manually enter if documenting later

**End time:**
- Recorded when you save/close
- Or manually adjust

**Duration calculated:**
- Exact minutes displayed
- Used for CPT code selection
- Rounded per Medicare guidelines

**Face-to-face time:**
- Only billable time counts
- Exclude breaks, no-shows
- Document start/end of actual therapy time

### Time-Based CPT Codes

| CPT Code | Time Range | Description |
|----------|------------|-------------|
| **90832** | 16-37 min | Psychotherapy |
| **90834** | 38-52 min | Psychotherapy |
| **90837** | 53-89 min | Psychotherapy |
| **90839** | 30-74 min | Crisis psychotherapy (first hour) |
| **90840** | Each additional 30 min | Crisis psychotherapy add-on |

**Add-on codes:**
- **+90785** Interactive complexity
- **+96127** Brief emotional/behavioral assessment (e.g., PHQ-9, GAD-7)

---

## Interactive Complexity

### When to Use Modifier 90785

Interactive complexity applies when communication is complicated by factors such as:

**Patient factors:**
- Severe emotional or behavioral disturbances
- Inability to communicate verbally
- Need for interpreter
- Developmental disabilities
- Cognitive impairments

**Environmental factors:**
- Maladaptive family dynamics
- Multiple participants (family members)
- Legal mandates (court-ordered)
- High-risk situations

**Documentation required:**
- Specific factor(s) present
- How it affected communication
- Additional time/effort required

<div class="disclaimer">
<strong>⚠️ Interactive Complexity Caution</strong><br><br>

<strong>Common audit target.</strong> Documentation must clearly support the use of this modifier. Vague statements like "patient was difficult" are insufficient.

<strong>Good documentation:</strong>
"Patient's 8-year-old daughter attended session at patient's request. Had to redirect daughter's interruptions multiple times and explain concepts at age-appropriate level, requiring additional clinical effort to conduct therapy effectively."
</div>

---

## Crisis Intervention

### When to Use CPT 90839/90840

Crisis psychotherapy applies when:
- Patient in urgent distress
- High suicide or violence risk
- Requires immediate intervention
- Treatment cannot wait for regular appointment

**Documentation required:**
- Nature of crisis
- Urgency of situation
- Interventions used
- Safety plan created/reviewed
- Level of risk after intervention
- Follow-up plans

**Time requirements:**
- 90839: First 30-74 minutes
- 90840: Each additional 30 minutes (can report multiple)

### Crisis Documentation Template

```
CRISIS PRESENTATION:
- Suicidal ideation: Active with plan
- Risk factors: Recent job loss, social isolation
- Protective factors: Has son, no access to means

INTERVENTIONS:
- Safety assessment conducted
- Means restriction counseling
- Created written safety plan
- Emergency contacts provided
- Scheduled follow-up in 24 hours

OUTCOME:
- Risk reduced to low after intervention
- Patient contracted for safety
- Agreed to remove firearms from home
- Identified support person to check in
```

---

## Assessment Administration

### Built-In Assessment Tools

**Depression:**
- PHQ-9 (9 items)
- PHQ-2 (brief screen)

**Anxiety:**
- GAD-7 (7 items)
- GAD-2 (brief screen)

**Substance Use:**
- AUDIT-C (alcohol, 3 items)
- DAST-10 (drugs, 10 items)

**PTSD:**
- PCL-5 (20 items)

**Mood:**
- MDQ (Mood Disorder Questionnaire)

### Administering Assessments

**During session:**
1. Go to **Assessment** tab
2. Select assessment tool
3. Read questions to patient OR have patient complete
4. Enter responses
5. System auto-calculates score
6. Interpret results (severity level shown)

**Billing:**
- Use CPT 96127 per assessment
- Can bill for multiple assessments same day
- Maximum 2 per day per Medicare guidelines

---

## Documentation Templates

### Custom Templates

**(Admin can create)**

**For specific visit types:**
- Initial psychiatric evaluation
- Medication management
- Group therapy
- Family therapy
- Case management

**Benefits:**
- Consistent documentation
- Ensure all required elements included
- Faster documentation
- Easier for AI to parse (better code suggestions)

### Using Templates

1. Open session documentation
2. Click **"Load Template"** dropdown
3. Select template
4. Fields pre-populate with standard text
5. Customize for this patient/session
6. Save

---

## Finalizing Documentation

### Required Elements

Before marking session complete, verify:
- ✅ Chief complaint documented
- ✅ Assessment conducted
- ✅ Treatment plan reviewed/updated
- ✅ Risk assessment completed (if required)
- ✅ Interventions documented
- ✅ Time tracked (start/end)
- ✅ Codes suggested/selected

### Signing Notes

**Electronic signature:**
- Click **"Sign and Close"**
- System timestamps signature
- Note becomes read-only
- Addendums can be added if corrections needed

**Legal standing:**
- Electronic signatures are legally equivalent to handwritten
- HIPAA-compliant
- Audit trail preserved

### Addendums

**If you need to correct a signed note:**

1. Open completed session
2. Click **"Add Addendum"**
3. Document correction:
   - What was incorrect
   - Correct information
   - Reason for correction
4. Sign addendum

**Effect:**
- Original note preserved (cannot be edited)
- Addendum shown separately with timestamp
- Audit trail shows who made correction when
- Maintains legal integrity

---

## Quality Documentation Tips

### For Better AI Code Suggestions

✅ **DO:**
- Use specific assessment scores (PHQ-9, GAD-7)
- Document exact session duration
- Note crisis interventions if used
- Mention if family present (interactive complexity)
- Use standard terminology

❌ **DON'T:**
- Be vague ("patient was anxious")
- Skip risk assessment
- Forget to document interventions used
- Use non-standard abbreviations

### For Medical Necessity

**Strong documentation includes:**
- Objective data (assessment scores)
- Specific symptoms and severity
- Functional impairments
- Progress or lack thereof
- Clinical reasoning for interventions

**Example - Good documentation:**
"Patient reports GAD-7 score of 18 (severe anxiety). Experiences daily panic attacks (4-5x/week) that interfere with work attendance. Used CBT techniques to identify triggers and developed coping strategies. Patient demonstrated understanding of square breathing technique. Homework: Practice breathing exercises 2x daily."

**Example - Poor documentation:**
"Patient anxious. Did therapy. Will follow up."

### For Audit Protection

**Payers look for:**
- Individualized treatment (not cookie-cutter notes)
- Medical necessity clearly documented
- Progress toward goals
- Clinical complexity supporting CPT code
- Time aligning with code billed

**Red flags:**
- Copy-pasted notes across sessions
- No mention of patient-specific details
- Time inconsistent with code
- Lack of clinical reasoning

---

## Auto-Save & Draft Management

### Automatic Saving

- **Every 30 seconds** - Draft saved to local storage
- **When navigating away** - Prompted to save or discard
- **Before timeout** - Draft preserved if session expires

### Recovering Drafts

If browser closes or crashes:
1. Return to Session Coding
2. Open same patient/session
3. System detects unsaved draft
4. Prompt: "Recover unsaved work?"
5. Click **"Yes"** to restore

---

## Keyboard Shortcuts

Speed up documentation:

| Shortcut | Action |
|----------|--------|
| `Ctrl + S` | Save draft |
| `Ctrl + Enter` | Sign and close |
| `Ctrl + M` | Start/stop microphone |
| `Tab` | Next field |
| `Shift + Tab` | Previous field |

---

## Integration with Coding & Billing

### How Documentation Flows to Billing

**1. Session documented** → Clinical content captured

**2. AI analyzes** → Suggests CPT codes based on:
- Duration
- Complexity factors
- Assessment scores
- Diagnosis alignment

**3. Biller reviews** → Sees:
- Suggested code with reasoning
- Can view session note summary (redacted PHI per role)
- Override if needed

**4. Claim created** → Documentation supports:
- Medical necessity
- CPT code appropriateness
- Diagnosis-procedure link

### Coding from Documentation

**What billing staff see:**
- Session duration (exact minutes)
- Complexity indicators:
  - Crisis intervention: Yes/No
  - Interactive complexity: Yes/No
  - Assessment administered: Which ones
- Diagnosis codes from assessment
- Risk level documented

**What billing staff DON'T see:**
- Detailed clinical notes (protected per role)
- Specific patient statements
- Full treatment plan details

**Balance:** Enough info to code properly, not so much as to violate minimum necessary principle.

---

## Common Mistakes to Avoid

### Insufficient Detail

❌ **Wrong:** "Patient depressed. Did CBT."

✅ **Right:** "Patient reports PHQ-9 score of 16 (moderately severe depression). Symptoms include depressed mood most days, anhedonia, sleep disturbance. Used cognitive restructuring to challenge negative automatic thought: 'I'm worthless.' Patient identified evidence contradicting this thought. Homework: Thought record to track cognitive distortions."

### Over-Documentation

❌ **Wrong:** 5 pages of word-for-word transcription

✅ **Right:** 1-2 paragraphs hitting key clinical points

**Quality > Quantity**

### Copy-Paste

❌ **Wrong:** Identical notes across multiple sessions

✅ **Right:** Individualized notes referencing specific session content

**Payers can detect template notes. Audit risk.**

### Time Inconsistencies

❌ **Wrong:** Billed 90837 (53+ minutes), note says "brief check-in"

✅ **Right:** Time, documentation, and code all align

### Missing Medical Necessity

❌ **Wrong:** No mention of symptoms, severity, or functional impairment

✅ **Right:** Specific symptoms, assessment scores, impact on functioning

---

## Best Practices

### Documentation Workflow

**During session:**
- Take brief notes on paper or device
- Use structured assessments
- Track start/end time

**Immediately after:**
- Document while fresh in memory
- Use speech-to-text for efficiency
- Review AI code suggestions
- Save and sign

**Same day completion:**
- Complete documentation within 24 hours
- Memory fades quickly
- Required for some payers (e.g., Medicare)

### Quality Checks

**Before signing:**
- ✅ All sections complete
- ✅ Spelling and grammar correct
- ✅ Patient-specific details included
- ✅ Risk assessment done
- ✅ Time accurate
- ✅ Codes appropriate

**Monthly review:**
- Admin or supervisor spot-checks notes
- Look for template language
- Verify clinical quality
- Provide feedback to clinicians

---

## Troubleshooting

### Speech-to-Text Not Working

**Check:**
- Microphone permission granted
- Microphone not in use by another app
- Browser is Chrome, Firefox, or Edge (Safari has issues)
- Internet connection stable

**Fix:**
- Refresh page
- Check browser settings → Privacy → Microphone
- Try different browser
- Use manual typing as backup

### Can't Find Session to Document

**Check:**
- Session date correct
- Right patient selected
- Appointment was marked complete
- Not already documented (check completed list)

### Lost Unsaved Work

**Auto-save usually recovers it:**
- Open same patient/session
- Click **"Recover Draft"** if prompted

**If not recovered:**
- Check browser local storage
- May need to re-document (best to save frequently!)

---

## Supervisor Review

**(For admins and clinical supervisors)**

### Reviewing Clinician Documentation

**1. Go to Session Coding**
2. **Filter by provider**
3. **Select date range**
4. **Review sessions**

**Look for:**
- Documentation quality
- Appropriate coding
- Risk assessments completed
- Medical necessity clear
- Time consistency

**Provide feedback:**
- Schedule monthly review meetings
- Highlight good examples
- Correct problematic patterns
- Additional training if needed

---

## Next Steps

- **Learn about coding:** [Session Coding](session-coding.md)
- **Submit claims:** [Billing & Claims](billing-claims.md)
- **See AI details:** [AI Features](ai-features.md)

---

<small>Last updated: January 2026</small>

