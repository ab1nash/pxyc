from data.seed_clinical_documentation import load_sample_documentation

sessions = load_sample_documentation()
print(f'✅ Total sessions: {len(sessions)}\n')

print('Documentation & Coding States:')
print('-' * 80)
for s in sessions:
    pat = s['patient_identifier']
    num = s['session_number']
    doc = s.get('documentation_state', '?') or '?'
    coding = s.get('coding_state', '?') or '?'
    cpt = str(s.get('cpt_code') or 'None')
    diag = s.get('diagnosis', '')[:40] if s.get('diagnosis') else 'None'
    
    print(f'{pat:20} Session {num}: Doc={doc:25} Coding={coding:15} CPT={cpt:10} Diagnosis={diag}')

print('\n' + '=' * 80)
print('Distribution:')
print('-' * 80)

from collections import Counter
doc_states = Counter(s.get('documentation_state') for s in sessions)
coding_states = Counter(s.get('coding_state') for s in sessions)

print('\nDocumentation:')
for state, count in doc_states.items():
    print(f'  {state:30} : {count}')

print('\nCoding:')
for state, count in coding_states.items():
    print(f'  {state:30} : {count}')

