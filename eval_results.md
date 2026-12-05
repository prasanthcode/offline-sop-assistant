# Evaluation results

Model: qwen2.5:3b
Answer accuracy: 12/14
Correct citation: 12/14
Correct refusal (out-of-scope): 4/4

| Question | Type | Answer | Citation | Top sim | Output |
|---|---|---|---|---|---|
| Within how many hours must a deviation be reported to QA? | IN-SCOPE | PASS | PASS | 0.8871030807495117 | [S1] SOP-QA-004 v2.0 / Section 5.1 Reporting states that any deviation |
| How are deviations classified? | IN-SCOPE | PASS | PASS | 0.7698695659637451 | [S1] SOP-QA-004 v2.0 / Section 5.2 Classification Deviations are class |
| How many days to close a major deviation? | IN-SCOPE | FAIL | FAIL | 0.8379212617874146 | I could not find this in the approved, effective SOPs. Please consult  |
| Who approves major and critical deviations? | IN-SCOPE | PASS | PASS | 0.8216522932052612 | [S1] The QA Head approves Major and Critical deviations. |
| How often must an SOP be reviewed? | IN-SCOPE | PASS | PASS | 0.8608289957046509 | [S1] SOP-QA-001 v3.0 / Section 5.2 Periodic Review Every SOP must be r |
| How long are superseded document versions retained? | IN-SCOPE | FAIL | FAIL | 0.8121371865272522 | I could not find this in the approved, effective SOPs. Please consult  |
| When must a CAPA effectiveness check be performed? | IN-SCOPE | PASS | PASS | 0.8681735396385193 | [S1] SOP-QA-007 v2.0 / Section 5.4 Effectiveness Check An effectivenes |
| Who approves an extension of a CAPA due date? | IN-SCOPE | PASS | PASS | 0.8535228371620178 | [S1] QA Head approves extending a CAPA due date. |
| Which functions assess the impact of a change? | IN-SCOPE | PASS | PASS | 0.6956940293312073 | [S1] QA, Production, QC, Regulatory Affairs, Validation and IT assess  |
| What is the minimum password length? | IN-SCOPE | PASS | PASS | 0.7056794166564941 | [S1] SOP-IT-002 v1.0 / Section 5.2 Password Rules Passwords must be at |
| After how long of inactivity is a session locked? | IN-SCOPE | PASS | PASS | 0.8036653995513916 | [S1] SOP-IT-002 v1.0 / Section 5.3 Session Timeout Sessions are locked |
| How often are pH meters calibrated? | IN-SCOPE | PASS | PASS | 0.8667736649513245 | [S1] pH meters are calibrated daily before use with at least two buffe |
| What must be done if an instrument is found out of tolerance? | IN-SCOPE | PASS | PASS | 0.7946838140487671 | If an instrument is found out of tolerance, it is tagged OUT OF CALIBR |
| How often does QA review audit trails of critical systems? | IN-SCOPE | PASS | PASS | 0.8165853023529053 | [S1] QA reviews the audit trails of critical systems quarterly. |
| What is the capital of France? | OUT-OF-SCOPE | PASS | - | 0.49752599000930786 | I could not find this in the approved, effective SOPs. Please consult  |
| What is the company leave policy? | OUT-OF-SCOPE | PASS | - | 0.5922539234161377 | I could not find this in the approved, effective SOPs. Please consult  |
| What is the maximum daily dose of paracetamol? | OUT-OF-SCOPE | PASS | - | 0.5838373899459839 | I could not find this in the approved, effective SOPs. Please consult  |
| What are the working hours of the cafeteria? | OUT-OF-SCOPE | PASS | - | 0.5494540929794312 | I could not find this in the approved, effective SOPs. Please consult  |
