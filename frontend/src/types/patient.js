// Patient type definitions (converted from TypeScript interfaces)

// Demographics object structure
export const Demographics = {
  first_name: '',
  last_name: '',
  date_of_birth: '',
  gender: 'M', // 'M' | 'F' | 'O' | 'U'
  phone: '',
  email: '',
  address: '',
  city: '',
  state: '',
  zip_code: '',
};

// Insurance information object structure
export const InsuranceInfo = {
  insurance_name: '',
  policy_number: '',
  group_number: '',
  subscriber_id: '',
  relationship_to_subscriber: 'self', // 'self' | 'spouse' | 'child' | 'other'
  effective_date: '',
  expiration_date: '',
};

// Pre-authorization object structure
export const PreAuthorization = {
  auth_number: '',
  service_type: '',
  approved_sessions: 0,
  used_sessions: 0,
  start_date: '',
  end_date: '',
  is_active: false,
};

// Patient object structure
export const Patient = {
  id: '',
  demographics: Demographics,
  insurance: InsuranceInfo,
  pre_auths: [],
  notes: '',
  created_at: '',
  updated_at: '',
};
