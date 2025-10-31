"""
Clinical Questionnaire Models
Based on comprehensive behavioral health documentation framework
Reference: Form_BHA_assess_diagnose.txt (Section 3: Mental Status Examination)
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


# Mental Status Examination Enums (from Table 1)

class GroomingHygiene(str, Enum):
    WELL_GROOMED = "Well-groomed"
    CASUALLY_GROOMED = "Casually groomed"
    METICULOUS = "Meticulous"
    DISHEVELED = "Disheveled"
    UNKEMPT = "Unkempt"
    MALODOROUS = "Malodorous"


class Dress(str, Enum):
    APPROPRIATE = "Appropriate for setting"
    INAPPROPRIATE = "Inappropriate"
    BIZARRE = "Bizarre"
    SEDUCTIVE = "Seductive"
    METICULOUS = "Meticulous"


class Attitude(str, Enum):
    COOPERATIVE = "Cooperative"
    FRIENDLY = "Friendly"
    HOSTILE = "Hostile"
    GUARDED = "Guarded"
    SUSPICIOUS = "Suspicious"
    APATHETIC = "Apathetic"
    SEDUCTIVE = "Seductive"
    EVASIVE = "Evasive"
    DEFENSIVE = "Defensive"


class EyeContact(str, Enum):
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"
    AVOIDANT = "Avoidant"
    INTENSE = "Intense"
    STARING = "Staring"


class MotorActivity(str, Enum):
    NORMAL = "Normal"
    CALM = "Calm"
    AGITATED = "Agitated"
    RESTLESS = "Restless"
    FIDGETY = "Fidgety"
    AKATHISIA = "Akathisia"
    BRADYKINESIA = "Bradykinesia"
    TICS = "Tics"
    TREMORS = "Tremors"
    STEREOTYPIES = "Stereotypies"
    POSTURING = "Posturing"
    WAXY_FLEXIBILITY = "Waxy flexibility"


class SpeechRate(str, Enum):
    NORMAL = "Normal"
    SLOW = "Slow"
    RAPID = "Rapid"
    PRESSURED = "Pressured"
    DELAYED_ONSET = "Delayed Onset"


class SpeechVolume(str, Enum):
    NORMAL = "Normal"
    SOFT = "Soft"
    LOUD = "Loud"
    MUTE = "Mute"
    MUMBLED = "Mumbled"


class SpeechArticulation(str, Enum):
    NORMAL = "Normal"
    ARTICULATE = "Articulate"
    SLURRED = "Slurred"
    MONOTONE = "Monotone"
    STUTTERING = "Stuttering"
    DYSARTHRIC = "Dysarthric"


class SpeechQuantity(str, Enum):
    NORMAL = "Normal"
    FLUENT = "Fluent"
    LOQUACIOUS = "Loquacious (talkative)"
    IMPOVERISHED = "Impoverished (paucity)"
    SPONTANEOUS = "Spontaneous"


class Mood(str, Enum):
    EUTHYMIC = "Euthymic (Normal)"
    DEPRESSED = "Depressed"
    ANXIOUS = "Anxious"
    ANGRY = "Angry"
    IRRITABLE = "Irritable"
    EUPHORIC = "Euphoric"
    FINE = "Fine"


class AffectRange(str, Enum):
    FULL_RANGE = "Full range"
    CONSTRICTED = "Constricted"
    BLUNTED = "Blunted"
    FLAT = "Flat"
    EXPANSIVE = "Expansive"


class AffectCongruency(str, Enum):
    CONGRUENT = "Congruent with mood"
    INCONGRUENT = "Incongruent with mood"


class AffectStability(str, Enum):
    STABLE = "Stable"
    LABILE = "Labile"


class ThoughtProcess(str, Enum):
    LOGICAL = "Logical"
    COHERENT = "Coherent"
    GOAL_DIRECTED = "Goal-directed"
    CIRCUMSTANTIAL = "Circumstantial"
    TANGENTIAL = "Tangential"
    LOOSE_ASSOCIATIONS = "Loose associations"
    FLIGHT_OF_IDEAS = "Flight of ideas"
    WORD_SALAD = "Word salad"
    INCOHERENT = "Incoherent"
    PERSEVERATIVE = "Perseverative"
    NEOLOGISMS = "Neologisms"
    CLANG_ASSOCIATIONS = "Clang associations"


class Alertness(str, Enum):
    ALERT = "Alert"
    DROWSY = "Drowsy"
    LETHARGIC = "Lethargic"
    OBTUNDED = "Obtunded"
    STUPOROUS = "Stuporous"
    COMATOSE = "Comatose"


class MemoryStatus(str, Enum):
    NO_IMPAIRMENT = "No impairment"
    SHORT_TERM_IMPAIRMENT = "Short-term impairment"
    LONG_TERM_IMPAIRMENT = "Long-term impairment"
    INTACT = "Intact"


class AttentionLevel(str, Enum):
    NORMAL = "Normal"
    DISTRACTED = "Distracted"
    INATTENTIVE = "Inattentive"
    FAIR = "Fair"
    POOR = "Poor"


class InsightLevel(str, Enum):
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"
    ABSENT = "Absent"


class JudgmentLevel(str, Enum):
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"
    IMPAIRED = "Impaired"


# Mental Status Examination Components

class MSEAppearance(BaseModel):
    """Appearance domain of MSE"""
    grooming_hygiene: GroomingHygiene
    dress: Dress
    apparent_age: str = Field(description="Appears stated age, older, or younger")
    comments: Optional[str] = None


class MSEBehavior(BaseModel):
    """Behavior/Attitude domain of MSE"""
    attitude: Attitude
    eye_contact: EyeContact
    motor_activity: MotorActivity
    general_behaviors: List[str] = Field(
        default_factory=list,
        description="Checkboxes: Bizarre behaviors, Impulsive, Disinhibited, Lethargic, Tearful, Inattentive, Distracted"
    )
    comments: Optional[str] = None


class MSESpeech(BaseModel):
    """Speech domain of MSE"""
    rate: SpeechRate
    volume: SpeechVolume
    rhythm_articulation: SpeechArticulation
    content_quantity: SpeechQuantity
    comments: Optional[str] = None


class MSEMoodAffect(BaseModel):
    """Mood and Affect domain of MSE"""
    stated_mood: Mood
    mood_quote: Optional[str] = Field(None, description="Patient's own words, e.g., 'I feel hopeless'")
    affect_range: AffectRange
    affect_congruency: AffectCongruency
    affect_stability: AffectStability
    affect_appropriateness: str = Field(description="Appropriate/Inappropriate to content")
    comments: Optional[str] = None


class MSEThought(BaseModel):
    """Thought Process and Content domain of MSE"""
    thought_process: ThoughtProcess
    thought_content_general: List[str] = Field(
        default_factory=list,
        description="Checkboxes: Appropriate, Depressed content, Anxious content, Obsessions, Ruminations, Worries, Phobias, Poverty of content"
    )
    delusions: List[str] = Field(
        default_factory=list,
        description="Checkboxes: No delusions, Grandiose, Persecutory, Somatic, Erotomanic, Jealous, Religious, Bizarre, Thought broadcasting, Thought insertion"
    )
    comments: Optional[str] = None


class MSEPerception(BaseModel):
    """Perception domain of MSE"""
    hallucinations: List[str] = Field(
        default_factory=list,
        description="Checkboxes: No hallucinations, Auditory, Visual, Olfactory, Gustatory, Tactile"
    )
    hallucination_description: Optional[str] = Field(
        None, 
        description="If present, describe, e.g., 'Reports hearing voices commenting on actions'"
    )
    illusions: List[str] = Field(
        default_factory=list,
        description="Checkboxes: No illusions, Derealization, Depersonalization"
    )
    comments: Optional[str] = None


class MSECognition(BaseModel):
    """Cognition domain of MSE"""
    alertness: Alertness
    orientation: List[str] = Field(
        default_factory=list,
        description="Checkboxes: Person, Place, Time, Situation (Oriented x4)"
    )
    memory: MemoryStatus
    memory_test_result: Optional[str] = Field(None, description="e.g., 'Recalled 3/3 objects after 5 minutes'")
    attention_concentration: AttentionLevel
    attention_test_result: Optional[str] = Field(None, description="e.g., 'Spelled WORLD backwards correctly'")
    fund_of_knowledge: str = Field(description="Age appropriate, Above average, Average, Below average")
    abstraction: str = Field(description="Intact, Impaired, Concrete")
    abstraction_test_result: Optional[str] = Field(None, description="e.g., proverb interpretation")
    comments: Optional[str] = None


class MSEInsightJudgment(BaseModel):
    """Insight and Judgment domain of MSE"""
    insight: InsightLevel
    judgment: JudgmentLevel
    judgment_test_result: Optional[str] = Field(
        None, 
        description="e.g., 'Reports would take stamped envelope to mailbox'"
    )
    reliability: str = Field(description="Reliable, Unreliable, Fair")
    comments: Optional[str] = None


class MentalStatusExamination(BaseModel):
    """
    Complete Mental Status Examination
    Based on Table 1 from behavioral health documentation framework
    """
    appearance: MSEAppearance
    behavior: MSEBehavior
    speech: MSESpeech
    mood_affect: MSEMoodAffect
    thought: MSEThought
    perception: MSEPerception
    cognition: MSECognition
    insight_judgment: MSEInsightJudgment
    completed_at: datetime = Field(default_factory=datetime.utcnow)
    
    def generate_narrative(self) -> str:
        """Generate narrative summary from structured selections"""
        parts = []
        
        # Appearance
        parts.append(f"Patient is {self.appearance.grooming_hygiene.value}, {self.appearance.dress.value.lower()}.")
        
        # Behavior
        parts.append(f"Attitude is {self.behavior.attitude.value.lower()} with {self.behavior.eye_contact.value.lower()} eye contact.")
        
        # Speech
        parts.append(f"Speech is {self.speech.rate.value.lower()} rate, {self.speech.volume.value.lower()} volume.")
        
        # Mood/Affect
        mood_text = f"Mood is described as '{self.mood_affect.stated_mood.value}'"
        if self.mood_affect.mood_quote:
            mood_text += f' (Patient stated: "{self.mood_affect.mood_quote}")'
        parts.append(f"{mood_text}. Affect is {self.mood_affect.affect_range.value.lower()}, {self.mood_affect.affect_congruency.value.lower()}, and {self.mood_affect.affect_stability.value.lower()}.")
        
        # Thought
        parts.append(f"Thought process is {self.thought.thought_process.value.lower()}.")
        
        # Perception
        if "No hallucinations" in self.perception.hallucinations:
            parts.append("No hallucinations reported.")
        elif self.perception.hallucination_description:
            parts.append(self.perception.hallucination_description)
        
        # Cognition
        oriented = len(self.cognition.orientation)
        parts.append(f"{self.cognition.alertness.value}, oriented x{oriented}.")
        
        # Insight/Judgment
        parts.append(f"Insight is {self.insight_judgment.insight.value.lower()}, judgment is {self.insight_judgment.judgment.value.lower()}.")
        
        return " ".join(parts)


# Risk Assessment (Section 2.4)

class RiskLevel(str, Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    IMMINENT = "Imminent"


class SuicidalIdeationStatus(str, Enum):
    CONVINCINGLY_DENIES = "Convincingly Denies"
    PASSIVE_SI = "Admits Passive SI (wish to be dead)"
    ACTIVE_SI = "Admits Active SI (thoughts of self-harm)"


class RiskAssessment(BaseModel):
    """
    Multidimensional Risk Assessment
    Based on Section 2.4 from documentation framework
    """
    # Suicidal Ideation
    suicidal_ideation_status: SuicidalIdeationStatus
    si_plan_present: Optional[bool] = None
    si_plan_details: Optional[str] = None
    si_intent_present: Optional[bool] = None
    si_means_access: Optional[bool] = None
    si_means_details: Optional[str] = None
    si_history_of_attempts: bool = False
    si_attempt_details: Optional[str] = None
    
    si_risk_factors: List[str] = Field(
        default_factory=list,
        description="Hopelessness, History of attempts, Family history, Substance use, Access to means, Poor support, Recent loss"
    )
    si_protective_factors: List[str] = Field(
        default_factory=list,
        description="Strong support, Responsibility to others, Future-oriented, Engaged in treatment, Religious/spiritual beliefs"
    )
    si_overall_risk: RiskLevel
    
    # Homicidal Ideation
    homicidal_ideation_status: str = "Convincingly Denies"
    hi_overall_risk: RiskLevel = RiskLevel.LOW
    
    # Non-Suicidal Self-Injury
    nssi_status: List[str] = Field(default_factory=lambda: ["No history"])
    nssi_details: Optional[str] = None
    
    # Abuse/Neglect
    abuse_risk: List[str] = Field(default_factory=lambda: ["No identified abuse/neglect risk"])
    
    assessed_at: datetime = Field(default_factory=datetime.utcnow)


# Standardized Assessment Tools (Section 2.5)

class StandardizedAssessmentResult(BaseModel):
    """Results from validated screening tools"""
    assessment_name: str
    score: Optional[int] = None
    interpretation: Optional[str] = None
    administered_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "assessment_name": "PHQ-9",
                    "score": 15,
                    "interpretation": "Moderately Severe Depression"
                },
                {
                    "assessment_name": "GAD-7",
                    "score": 12,
                    "interpretation": "Moderate Anxiety"
                },
                {
                    "assessment_name": "ASQ",
                    "score": None,
                    "interpretation": "Screen Positive"
                }
            ]
        }


# Composite Clinical Note (per AI Tech Spec)

class CompositeClinicalNote(BaseModel):
    """
    Unified clinical note combining structured + unstructured data
    Per AI-Tech Spec Section III
    """
    session_id: str
    session_start: datetime
    session_end: datetime
    duration_minutes: int
    
    # Transcribed audio (from Speech-to-Text)
    audio_transcript: Optional[str] = None
    
    # Structured questionnaire data
    mental_status_exam: Optional[MentalStatusExamination] = None
    risk_assessment: Optional[RiskAssessment] = None
    standardized_assessments: List[StandardizedAssessmentResult] = Field(default_factory=list)
    
    # Session content (from progress note Section 4)
    subjective_report: Optional[str] = None
    interventions_used: List[str] = Field(
        default_factory=list,
        description="Active listening, CBT, Behavioral activation, Psychoeducation, etc."
    )
    content_of_therapy: Optional[str] = None
    progress_toward_goals: Optional[str] = None
    
    # Clinical formulation
    clinical_summary: Optional[str] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str  # Provider ID
    clinic_id: str
    patient_id: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/processing"""
        return self.model_dump()
    
    def get_narrative_summary(self) -> str:
        """Generate comprehensive narrative from all components"""
        parts = []
        
        if self.subjective_report:
            parts.append(f"Subjective: {self.subjective_report}")
        
        if self.mental_status_exam:
            parts.append(f"MSE: {self.mental_status_exam.generate_narrative()}")
        
        if self.audio_transcript:
            parts.append(f"Session Content: {self.audio_transcript[:500]}...")  # Truncate for summary
        
        if self.interventions_used:
            parts.append(f"Interventions: {', '.join(self.interventions_used)}")
        
        if self.progress_toward_goals:
            parts.append(f"Progress: {self.progress_toward_goals}")
        
        return "\n\n".join(parts)

