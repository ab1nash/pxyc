"""
Procedure Coding Engine - CPT code selection, POS determination, and modifier application
"""
from typing import List, Dict, Any
from app.core.medical_coding.base_engine import BaseEngine
from app.models.canonical_claim import ServiceLine


class ProcedureCodingEngine(BaseEngine):
    """
    Procedure & Service Coding Engine
    
    Responsible for:
    1. CPT code selection based on service type and duration
    2. Place of Service (POS) code determination
    3. Modifier application (telehealth, etc.)
    """
    
    # CPT code mapping by service type and duration
    CPT_CODES = {
        "Individual Psychotherapy": [
            {"code": "90832", "min_duration": 16, "max_duration": 37, "description": "Psychotherapy, 30 minutes"},
            {"code": "90834", "min_duration": 38, "max_duration": 52, "description": "Psychotherapy, 45 minutes"},
            {"code": "90837", "min_duration": 53, "max_duration": 999, "description": "Psychotherapy, 60 minutes"}
        ],
        "Diagnostic Evaluation": [
            {"code": "90791", "min_duration": 0, "max_duration": 999, "description": "Psychiatric diagnostic evaluation"},
            {"code": "90792", "min_duration": 0, "max_duration": 999, "description": "Psychiatric diagnostic evaluation with medical services"}
        ],
        "Family Therapy": [
            {"code": "90846", "min_duration": 0, "max_duration": 999, "description": "Family psychotherapy (without patient)"},
            {"code": "90847", "min_duration": 0, "max_duration": 999, "description": "Family psychotherapy (with patient)"}
        ],
        "Group Therapy": [
            {"code": "90853", "min_duration": 0, "max_duration": 999, "description": "Group psychotherapy"}
        ],
        "Crisis Intervention": [
            {"code": "90839", "min_duration": 30, "max_duration": 74, "description": "Psychotherapy for crisis, first 60 minutes"},
            {"code": "90840", "min_duration": 75, "max_duration": 999, "description": "Psychotherapy for crisis, each additional 30 minutes", "is_addon": True}
        ]
    }
    
    # Place of Service codes
    POS_CODES = {
        "Office": "11",
        "Home": "12",
        "Telehealth_Home": "10",
        "Telehealth_Other": "02",
        "School": "03",
        "Hospital_Outpatient": "22",
        "Community_Mental_Health": "53"
    }
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process service details into coded service lines
        
        Args:
            context: Contains service_context with appointment details
            
        Returns:
            Updated context with 'service_lines' key containing ServiceLine list
        """
        service_context = context["service_context"]
        appointment_details = service_context.appointment_details
        
        # Get rendering provider NPI
        rendering_provider_npi = context.get("rendering_provider", {}).get("npi", "")
        
        # Create list to hold all service lines
        service_lines = []
        
        # Process primary session
        service_line = self._create_service_line(
            appointment_details=appointment_details,
            service_type=service_context.service_type,
            rendering_provider_npi=rendering_provider_npi,
            is_emergency=service_context.is_emergency,
            context=context
        )
        service_lines.append(service_line)
        self.log(f"Created primary service line: CPT {service_line.cpt_code}, Date {service_line.date_of_service}")
        
        # Process additional sessions if present
        if service_context.additional_sessions:
            for idx, add_session in enumerate(service_context.additional_sessions, start=2):
                additional_line = self._create_service_line(
                    appointment_details=add_session,
                    service_type=add_session.get("modality", service_context.service_type),
                    rendering_provider_npi=rendering_provider_npi,
                    is_emergency=service_context.is_emergency,
                    context=context
                )
                service_lines.append(additional_line)
                self.log(f"Created additional service line {idx}: CPT {additional_line.cpt_code}, Date {additional_line.date_of_service}")
        
        context["service_lines"] = service_lines
        self.log(f"Total service lines created: {len(service_lines)}")
        
        return context
    
    def _create_service_line(
        self, 
        appointment_details: Dict[str, Any],
        service_type: str,
        rendering_provider_npi: str,
        is_emergency: bool,
        context: Dict[str, Any]
    ) -> ServiceLine:
        """
        Create a single service line from appointment details
        
        Args:
            appointment_details: Dict with date, duration, modality, etc.
            service_type: Type of service
            rendering_provider_npi: Provider NPI
            is_emergency: Emergency flag
            context: Full context for diagnosis pointers, etc.
            
        Returns:
            ServiceLine object
        """
        # Extract key fields
        duration = appointment_details.get("duration", 45)  # minutes
        modality = appointment_details.get("modality", "In-Person")
        patient_location = appointment_details.get("patient_location", "Office")
        date_of_service = appointment_details.get("date", None)
        
        # Use provided CPT code if available, otherwise select based on duration
        if appointment_details.get("cpt_code"):
            cpt_code = appointment_details.get("cpt_code")
            self.log(f"Using provided CPT code: {cpt_code}")
        else:
            cpt_code = self._select_cpt_code(service_type, duration)
            self.log(f"Selected CPT code: {cpt_code} for {service_type}, {duration}min")
        
        # Determine POS code
        pos_code = self._determine_pos_code(modality, patient_location)
        
        # Apply modifiers
        modifiers = self._apply_modifiers(cpt_code, pos_code, modality, context)
        
        # Create service line
        service_line = ServiceLine(
            date_of_service=date_of_service or "2024-01-01",
            place_of_service=pos_code,
            cpt_code=cpt_code,
            modifiers=modifiers,
            diagnosis_pointers=[context.get("default_diagnosis_pointer", "A")],
            charges=self._get_service_charge(cpt_code),
            units=1,
            rendering_provider_npi=rendering_provider_npi,
            is_emergency=is_emergency
        )
        
        return service_line
    
    def _select_cpt_code(self, service_type: str, duration: int) -> str:
        """
        Select appropriate CPT code based on service type and duration
        
        Args:
            service_type: Type of service (e.g., "Individual Psychotherapy")
            duration: Session duration in minutes
            
        Returns:
            5-character CPT code
        """
        service_codes = self.CPT_CODES.get(service_type, self.CPT_CODES["Individual Psychotherapy"])
        
        # Find matching code by duration
        for code_info in service_codes:
            if code_info.get("is_addon"):
                continue  # Skip add-on codes for now
            min_dur = code_info.get("min_duration", 0)
            max_dur = code_info.get("max_duration", 999)
            if min_dur <= duration <= max_dur:
                return code_info["code"]
        
        # Default to 45-minute individual psychotherapy if no match
        return "90834"
    
    def _determine_pos_code(self, modality: str, patient_location: str) -> str:
        """
        Determine Place of Service code
        
        Args:
            modality: Service modality (In-Person, Telehealth, etc.)
            patient_location: Where patient was during service
            
        Returns:
            2-digit POS code
        """
        if "telehealth" in modality.lower() or "virtual" in modality.lower():
            if "home" in patient_location.lower():
                return self.POS_CODES["Telehealth_Home"]  # 10
            else:
                return self.POS_CODES["Telehealth_Other"]  # 02
        elif "home" in patient_location.lower():
            return self.POS_CODES["Home"]  # 12
        elif "school" in patient_location.lower():
            return self.POS_CODES["School"]  # 03
        else:
            return self.POS_CODES["Office"]  # 11
    
    def _apply_modifiers(self, cpt_code: str, pos_code: str, modality: str, context: dict) -> List[str]:
        """
        Apply appropriate modifiers based on service context
        
        Args:
            cpt_code: CPT code
            pos_code: Place of service code
            modality: Service modality
            context: Full context with payer info
            
        Returns:
            List of modifier codes
        """
        modifiers = []
        
        # Telehealth modifier 95 for synchronous audio/video
        if "telehealth" in modality.lower() and "audio" in modality.lower() and "video" in modality.lower():
            modifiers.append("95")
            self.log("Applied modifier 95 (Synchronous Telehealth)")
        
        # Audio-only telehealth modifier 93 (Medicare specific)
        elif "audio only" in modality.lower() or "telephone" in modality.lower():
            # Check if payer is Medicare
            payer_type = context.get("payer_info", {}).get("type", "")
            if "medicare" in payer_type.lower():
                modifiers.append("93")
                self.log("Applied modifier 93 (Audio-Only Telehealth - Medicare)")
        
        return modifiers
    
    def _get_service_charge(self, cpt_code: str) -> float:
        """
        Get standard charge for CPT code
        
        In production, this would query the provider fee schedule
        For now, return typical behavioral health rates
        """
        charge_map = {
            "90791": 200.0,  # Diagnostic evaluation
            "90792": 250.0,  # Diagnostic eval with medical
            "90832": 100.0,  # 30-minute therapy
            "90834": 150.0,  # 45-minute therapy
            "90837": 200.0,  # 60-minute therapy
            "90846": 150.0,  # Family therapy without patient
            "90847": 175.0,  # Family therapy with patient
            "90853": 120.0,  # Group therapy
            "90839": 200.0,  # Crisis intervention
            "90840": 100.0   # Crisis add-on
        }
        return charge_map.get(cpt_code, 150.0)

