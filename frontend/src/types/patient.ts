export interface Demographics {
  first_name: string;
  last_name: string;
  date_of_birth: string;
  gender: 'M' | 'F' | 'O' | 'U';
  phone?: string;
  email?: string;
  address?: string;
  city?: string;
  state: string;
  zip_code?: string;
}

export interface InsuranceInfo {
  insurance_name: string;
  policy_number: string;
  group_number?: string;
  subscriber_id: string;
  relationship_to_subscriber: 'self' | 'spouse' | 'child' | 'other';
  effective_date: string;
  expiration_date?: string;
}

export interface PreAuthorization {
  auth_number: string;
  service_type: string;
  approved_sessions: number;
  used_sessions: number;
  start_date: string;
  end_date: string;
  is_active: boolean;
}

export interface Patient {
  id: string;
  demographics: Demographics;
  insurance: InsuranceInfo;
  pre_auths: PreAuthorization[];
  notes?: string;
  created_at: string;
  updated_at: string;
}
