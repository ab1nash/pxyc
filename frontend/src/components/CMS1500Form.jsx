/**
 * CMS-1500 Visual Form Component
 * 
 * Lightweight HTML/CSS replica of CMS-1500 (02/12) form
 * Shows real-time updates as user edits claim data
 */
import React from 'react';
import { Box, Typography, TextField, Paper } from '@mui/material';
import '../styles/CMS1500Form.css';

const CMS1500Form = ({ claimData, onFieldChange, editable = false }) => {
  const handleChange = (field, value) => {
    if (editable && onFieldChange) {
      onFieldChange(field, value);
    }
  };

  const renderField = (field, value, readOnly = false) => {
    if (!editable || readOnly) {
      return <span className="form-value">{value || ''}</span>;
    }
    return (
      <input
        type="text"
        value={value || ''}
        onChange={(e) => handleChange(field, e.target.value)}
        className="form-input"
      />
    );
  };

  const renderCheckbox = (field, checked) => {
    return (
      <span className={`checkbox ${checked ? 'checked' : ''}`}>
        {checked ? 'X' : ''}
      </span>
    );
  };

  return (
    <Paper className="cms1500-container" elevation={3}>
      {/* Header */}
      <Box className="form-header">
        <Typography variant="caption" className="header-text">
          HEALTH INSURANCE CLAIM FORM
        </Typography>
        <Typography variant="caption" className="header-subtext">
          APPROVED BY NATIONAL UNIFORM CLAIM COMMITTEE (NUCC) 02/12
        </Typography>
      </Box>

      {/* Carrier Block */}
      <Box className="carrier-block">
        <Typography variant="caption" className="label">PAYER NAME</Typography>
        <div className="carrier-info">
          {renderField('payer_name', claimData?.payer?.name, true)}
        </div>
        <div className="carrier-address">
          {renderField('payer_address', claimData?.payer?.address, true)}
        </div>
      </Box>

      {/* Main Form Grid */}
      <Box className="form-grid">
        {/* Box 1 - Insurance Type */}
        <Box className="form-box box-1">
          <Typography variant="caption" className="box-label">
            1. MEDICARE {renderCheckbox('insurance_type', claimData?.payer?.type === 'Medicare')}
            MEDICAID {renderCheckbox('insurance_type', claimData?.payer?.type === 'Medicaid')}
            TRICARE {renderCheckbox('insurance_type', claimData?.payer?.type === 'Tricare')}
            OTHER {renderCheckbox('insurance_type', claimData?.payer?.type === 'Commercial')}
          </Typography>
        </Box>

        {/* Box 1a - Insured's ID */}
        <Box className="form-box box-1a">
          <Typography variant="caption" className="box-label">1a. INSURED'S I.D. NUMBER</Typography>
          {renderField('member_id', claimData?.insured?.member_id, true)}
        </Box>

        {/* Box 2 - Patient's Name */}
        <Box className="form-box box-2">
          <Typography variant="caption" className="box-label">2. PATIENT'S NAME</Typography>
          {renderField('patient_name', 
            `${claimData?.patient?.last_name || ''}, ${claimData?.patient?.first_name || ''}`,
            true
          )}
        </Box>

        {/* Box 3 - Patient's Birth Date, Sex */}
        <Box className="form-box box-3">
          <Typography variant="caption" className="box-label">3. PATIENT'S BIRTH DATE | SEX</Typography>
          <div className="inline-fields">
            {renderField('patient_dob', claimData?.patient?.date_of_birth, true)}
            <span>M {renderCheckbox('sex', claimData?.patient?.gender === 'M')}</span>
            <span>F {renderCheckbox('sex', claimData?.patient?.gender === 'F')}</span>
          </div>
        </Box>

        {/* Box 4 - Insured's Name */}
        <Box className="form-box box-4">
          <Typography variant="caption" className="box-label">4. INSURED'S NAME</Typography>
          {renderField('insured_name', claimData?.insured?.name, true)}
        </Box>

        {/* Box 5 - Patient's Address */}
        <Box className="form-box box-5">
          <Typography variant="caption" className="box-label">5. PATIENT'S ADDRESS</Typography>
          <div className="address-block">
            {renderField('patient_address', claimData?.patient?.address, true)}
            <div>{renderField('patient_city', claimData?.patient?.city, true)}, {renderField('patient_state', claimData?.patient?.state, true)} {renderField('patient_zip', claimData?.patient?.zip_code, true)}</div>
          </div>
        </Box>

        {/* Box 11 - Insured's Policy Group */}
        <Box className="form-box box-11">
          <Typography variant="caption" className="box-label">11. INSURED'S POLICY GROUP OR FECA NUMBER</Typography>
          {renderField('group_number', claimData?.insured?.group_number, true)}
        </Box>

        {/* Box 21 - Diagnosis Codes */}
        <Box className="form-box box-21">
          <Typography variant="caption" className="box-label">21. DIAGNOSIS OR NATURE OF ILLNESS OR INJURY</Typography>
          <div className="diagnosis-grid">
            {claimData?.diagnoses?.slice(0, 12).map((diag, idx) => (
              <div key={idx} className="diagnosis-item">
                <span className="diagnosis-pointer">{diag.pointer}.</span>
                {renderField(`diagnosis_${diag.pointer}`, diag.code)}
              </div>
            ))}
          </div>
          <div className="icd-indicator">
            ICD Ind: {renderCheckbox('icd_ind', true)} 0=ICD-10
          </div>
        </Box>

        {/* Box 23 - Prior Authorization */}
        <Box className="form-box box-23">
          <Typography variant="caption" className="box-label">23. PRIOR AUTHORIZATION NUMBER</Typography>
          {renderField('prior_auth', claimData?.claim_details?.prior_authorization_number)}
        </Box>

        {/* Box 24 - Service Lines */}
        <Box className="form-box box-24">
          <Typography variant="caption" className="box-label">24. SERVICE LINES</Typography>
          <div className="service-lines-header">
            <span>A. DATE(S) OF SERVICE</span>
            <span>B. POS</span>
            <span>D. PROCEDURES, SERVICES, OR SUPPLIES</span>
            <span>E. DIAGNOSIS POINTER</span>
            <span>F. $ CHARGES</span>
            <span>G. UNITS</span>
            <span>J. RENDERING PROVIDER ID</span>
          </div>
          {claimData?.service_lines?.slice(0, 6).map((line, idx) => (
            <div key={idx} className="service-line-row">
              <span className="sl-date">{renderField(`sl_${idx}_date`, line.date_of_service, true)}</span>
              <span className="sl-pos">{renderField(`sl_${idx}_pos`, line.place_of_service)}</span>
              <span className="sl-cpt">
                {renderField(`sl_${idx}_cpt`, line.cpt_code)}
                {line.modifiers?.map((mod, i) => (
                  <span key={i} className="modifier">{renderField(`sl_${idx}_mod_${i}`, mod)}</span>
                ))}
              </span>
              <span className="sl-diag">
                {renderField(`sl_${idx}_diag`, line.diagnosis_pointers?.join(','))}
              </span>
              <span className="sl-charges">{renderField(`sl_${idx}_charges`, `$${line.charges?.toFixed(2)}`, true)}</span>
              <span className="sl-units">{renderField(`sl_${idx}_units`, line.units, true)}</span>
              <span className="sl-npi">{renderField(`sl_${idx}_npi`, line.rendering_provider_npi, true)}</span>
            </div>
          ))}
        </Box>

        {/* Box 25 - Federal Tax ID */}
        <Box className="form-box box-25">
          <Typography variant="caption" className="box-label">25. FEDERAL TAX I.D. NUMBER</Typography>
          {renderField('tax_id', claimData?.billing_provider?.tax_id, true)}
          <span>SSN {renderCheckbox('ssn', false)} EIN {renderCheckbox('ein', true)}</span>
        </Box>

        {/* Box 28 - Total Charge */}
        <Box className="form-box box-28">
          <Typography variant="caption" className="box-label">28. TOTAL CHARGE</Typography>
          {renderField('total_charges', `$${claimData?.claim_totals?.total_charges?.toFixed(2) || '0.00'}`, true)}
        </Box>

        {/* Box 29 - Amount Paid */}
        <Box className="form-box box-29">
          <Typography variant="caption" className="box-label">29. AMOUNT PAID</Typography>
          {renderField('amount_paid', `$${claimData?.claim_totals?.amount_paid?.toFixed(2) || '0.00'}`, true)}
        </Box>

        {/* Box 31 - Physician Signature */}
        <Box className="form-box box-31">
          <Typography variant="caption" className="box-label">31. SIGNATURE OF PHYSICIAN OR SUPPLIER</Typography>
          <div className="signature-line">Signature on File</div>
          <div className="signature-date">{new Date().toLocaleDateString()}</div>
        </Box>

        {/* Box 32 - Service Facility */}
        <Box className="form-box box-32">
          <Typography variant="caption" className="box-label">32. SERVICE FACILITY LOCATION INFORMATION</Typography>
          {claimData?.service_facility ? (
            <div>
              {renderField('facility_name', claimData.service_facility.name, true)}
              <div>{renderField('facility_address', claimData.service_facility.address, true)}</div>
              <div className="facility-npi">NPI: {renderField('facility_npi', claimData.service_facility.npi, true)}</div>
            </div>
          ) : (
            <span className="form-value">SAME</span>
          )}
        </Box>

        {/* Box 33 - Billing Provider */}
        <Box className="form-box box-33">
          <Typography variant="caption" className="box-label">33. BILLING PROVIDER INFO & PH #</Typography>
          <div>
            {renderField('billing_provider', claimData?.billing_provider?.full_name, true)}
            <div>{renderField('billing_address', claimData?.billing_provider?.address, true)}</div>
            <div>{renderField('billing_phone', claimData?.billing_provider?.phone, true)}</div>
            <div className="billing-npi">
              <span>a. NPI: {renderField('billing_npi', claimData?.billing_provider?.npi, true)}</span>
              <span>b. Taxonomy: {renderField('taxonomy', claimData?.billing_provider?.taxonomy_code, true)}</span>
            </div>
          </div>
        </Box>
      </Box>

      {/* Form Footer */}
      <Box className="form-footer">
        <Typography variant="caption">
          NUCC Instruction Manual available at: www.nucc.org
        </Typography>
      </Box>
    </Paper>
  );
};

export default CMS1500Form;

