# Riverside Intake Evidence Packet

Use this packet to investigate affiliated-primary-care referrals to neurology from referral order to first recorded administrative completion.
The AP17 records below are selected from the Riverside v2.0.0 initial extract as of December 31, 2025.
The briefing notes, stakeholder responses, pilot inputs, and January observation exercises are supplied teaching material.
The January exercises use separate packet IDs and a separate cutoff.

## Scope and Authority Brief

On January 8, 2026, Dana Whitaker asks Morgan Ellis to prepare the first evidence review.
The team has one working week.
It can review the central intake extract and up to six packet histories with AP17 if the practice approves access.
The broader baseline can describe affiliated-primary-care referrals to neurology. A paired intake and practice review starts with AP17.

| Role | What they can contribute or decide |
|---|---|
| Morgan Ellis, Yellow Belt | Prepare the record trace and bring unresolved questions to Dana. |
| Dana Whitaker, Black Belt | Review the proposed scope and the evidence plan with Morgan. |
| Tasha Reed, central intake | Explain the work and request the intake records. The central-intake manager owns the process and approves access to intake records. |
| Marisol Vega, referring practices | Explain AP17's queue. The AP17 practice manager must authorize a review of its local worklist. |
| Ben Holloway, specialty scheduling | Explain how scheduling reads the status. Scheduling and clinical review remain outside the proposed observation window. |
| Ruth Bennett, patient relations | Supply de-identified patient accounts and explain the limits of her complaint sample. |
| Elaine Porter, sponsor | Authorize a modest operational pilot. Staffing and clinical-capacity changes require the relevant functional owners. |

The extract shows the sender on recorded activities.
The AP17 worklist is where the team would look for who actually accepted a particular next action.
Local worklist access is pending. Dana asks for a named person to resolve it.

## Stakeholder Accounts and Review

Ruth and Morgan gathered these short accounts after the January 8 meeting.
Keep the source ID with any excerpt you use.
Read each account for the need it expresses, propose a theme, and retain an account that complicates that theme.

| ID | Source and how it was gathered | Account |
|---|---|---|
| V1 | Patient callback to Ruth after a complaint | “The clinic said it sent everything. I still did not know who should call me or when to try again.” |
| V2 | Patient invited from the completed-referral list | “I could wait through the weekend once I had a name and a day to check back.” |
| V3 | Patient reached during a return call | “Give me a date to ask again. I work during the day and cannot keep calling two offices.” |
| V4 | AP17 coordinator interviewed at the practice | “When a request says which document is missing, I can send it. When it only says incomplete, I have to call intake.” |
| V5 | Intake coordinator during a worklist walk-through | “I can send the request before I know who is covering it at the practice.” |
| V6 | Scheduling lead reviewing a status screen | “The packet can be complete before we know who can give the patient a next step.” |
| V7 | Sponsor at the scope review | “Show whether the change reduces repeat calls and who does the extra work if it does.” |

Ruth initially invited only people who had complained.
Morgan later asked one patient on the completed-referral list to describe what worked.
The accounts still miss people who could not be reached.

At the review, Ruth proposes requiring a named person in every status message.
Marisol says assigning a named person can be brittle when coverage changes during the day.
Tasha can record the responsible office, a contact route, and a promised check-back time.
Use the disagreement to revise the proposed requirement and specify what an auditor could observe.

### Supplied Kano Responses

These are three practice interviews with patients, collected individually.
For each feature, the interviewer asked how the person felt **with** it and **without** it.
The paired responses below are in that order.

| Feature | Patient A | Patient B | Patient C |
|---|---|---|---|
| Message names the responsible office and when to check back | Expect it / Dislike it | Expect it / Dislike it | Like it / Dislike it |
| Receive a correct first status within one business day | Like it / Dislike it | Like it / Dislike it | Expect it / Dislike it |
| Receive a message as soon as intake changes the status | Like it / Neutral | Like it / Neutral | Neutral / Neutral |

For these paired responses, *expect/dislike* points to a must-have, *like/dislike* to a performance requirement, *like/neutral* to a potential delight, and *neutral/neutral* to indifference.
Classify the responses separately, retain differences, and state how the small, selected sample limits any priority decision.

## Pilot Inputs

Elaine wants a six-month estimate for a clearer document-request handoff.
Use the same six-month window across costs and benefits.
Every input below is a planning assumption. Revise it if observation changes the estimate.

| Input for Option A | Value or assumption |
|---|---|
| Packets per month in the proposed pilot scope | 120 |
| Avoidable staff time per packet | 10 minutes |
| Loaded regular labor cost | $36 per hour |
| Removable paid overtime | Up to 12 hours per month at $45 per hour, conditional on a roster change |
| Initial training and setup | $900 in month 0 |
| Ongoing cost | $120 per month |
| Discount rate for the supplied comparison | 1% per month |

Use released hours to describe capacity. For the cash case, count only overtime actually removed from the roster.
Both figures describe use of the same recovered time.
Adding a dollar valuation of the released hours to overtime savings would count some hours twice.

| Quality-cost item for a separate monthly estimate | Basis |
|---|---|
| Prevention | $60 of template maintenance |
| Appraisal | $60 of scheduled packet checks |
| Internal failure | 20 extra packet returns at an estimated $6 each |
| External failure | 10 patient callbacks to correct a missing or incorrect status at $8 each |

The four items are distinct within this estimate. The first two make up Option A's $120 recurring cost.
Avoided failures can help explain the opportunity, but any cash benefit belongs in the cash case only once.
For a statement exercise, suppose the team accepts the $120 service in month 1 and pays the invoice in month 2.
Record the month 1 expense and payable, and the month 2 cash payment and settlement of the payable.

Option B costs $1,450 upfront and nets $600 cash per month under its assumptions.
It asks AP17 to send a daily reconciliation list, and the practice has yet to agree to staff it.
Compare the two schedules and name the assumption or approval that could change your recommendation.

| Month | Option A net cash | Option B net cash |
|---|---:|---:|
| 0 | −$900 | −$1,450 |
| 1 through 6, each month | $420 | $600 |

The month-by-month amounts are in [pilot_cash_flows.csv](pilot_cash_flows.csv).

## Observe and Code the Handoff

### Stated procedure

Central intake receives the order and checks the required fields and attachments.
If information is missing, intake sends a specific request to the referring practice.
After the practice supplies the information, intake reviews the packet again and records administrative completion when it can move on.
A request can be visible at intake before the practice has assigned someone to answer it.

Use the four column headings below as a blank check sheet. Make one row per referral.

| Referral ID | Any document request recorded by cutoff? | First recorded completion occurrence date or unresolved | Supporting event IDs and one gap |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

### Source records

All three referrals are for neurology, ordered by affiliated practice AP17.
These are selected administrative fields from the initial archive.
The event table preserves all four selected event types for the three IDs.

Download the [referral excerpt](referral_excerpt.csv) and the [event excerpt](event_excerpt.csv) to reproduce the check.

| Referral ID | Order date |
|---|---|
| RV2-0084573 | 2025-11-03 |
| RV2-0085607 | 2025-11-05 |
| RV2-0101211 | 2025-12-29 |

| Referral ID suffix | Event ID | Event | Occurred | Recorded |
|---|---|---|---|---|
| 84573 | EV00556571 | Order received | Nov 3 | Nov 3 |
| 84573 | EV00556572 | Administrative completion | Nov 3 | Nov 6 |
| 85607 | EV00563337 | Order received | Nov 5 | Nov 5 |
| 85607 | EV00563338 | Documents requested | Nov 5 | Nov 5 |
| 85607 | EV00563339 | Documents received | Nov 11 | Nov 13 |
| 85607 | EV00563340 | Administrative completion | Nov 11 | Nov 12 |
| 101211 | EV00665731 | Order received | Dec 29 | Dec 29 |

Use December 31, 2025 as the availability cutoff.
Check the recorded date for visibility, and calculate elapsed calendar days from the order date to the first visible completion's occurrence date.
Keep same-day completion as zero.
Code no matching completion as unresolved at the cutoff.
The two November 11 occurrences share a date. Day-level records leave their within-day ordering open.

For the draft map, label a return to review and an expected handoff to AP17.
Use the procedure and the observed records together, and mark any actor or transition that needs confirmation.
The start step can use `referral_order`. Use `administrative_completion` as the step ID for the `admin_complete` evidence mapping.

### Repeated observation and movement

Two observers timed the same replayed task with a reviewed reference of 75 seconds.
Each observer repeated the timing without seeing the other's results.

| Observer | First reading, s | Second reading, s |
|---|---:|---:|
| A | 75 | 76 |
| B | 89 | 90 |

Readings cluster within each observer and differ between observers.
When B was asked where the timer stopped, B pointed to the saved-status confirmation. The timing rule ends at completion of the check.
The replay supports a check of repeatability, between-observer agreement, and possible bias at this duration. A range of durations or dates would be needed to check linearity or stability.

For the movement exercise, use this companion intake-room layout. The lines are corridors and each dash or bar is one metre.

```text
I----S
     |
     |
     |
     R
```

`I` is the intake desk, `S` the shared scanner, and `R` the review station.
One observed paper packet followed I → S → I → S → R → S → I.
Trace the route and mark the repeated legs.
The route is a supplied floor observation from the exercise room.

### Timed tasks and packet inspections

Use these January 12 practice observations separately from the December 31 archive.
The clock runs in local minutes from packet open to administrative completion. The observation window ends at noon. A blank completion means the packet was still unresolved at that cutoff.
For the two timed packets, the supplied classroom value-added convention counts the successful review that establishes a usable packet. Administrative confirmation, requests, and repeat handling are recorded as active work with a different classification. Compare how a stricter value-added definition would change PCE.

| Machine-readable file | Records and checks |
|---|---|
| [packets.csv](packets.csv) | Eight packet boundaries and entry routes. Six completed packets entered the standard route. OBS-07 entered the additional-verification route and OBS-08 remained unresolved. |
| [task_observations.csv](task_observations.csv) | Seven nonoverlapping timed tasks across OBS-01 and OBS-03. Sum active task minutes by packet. The difference from elapsed minutes is time outside the listed active tasks. |
| [packet_attempts.csv](packet_attempts.csv) | Ordered pass or return attempts by packet and stage. The standard route requires `packet_check` and `completion_verify`. OBS-07 also requires `additional_verify`. Use stage eligibility and the order of attempts when computing first-pass results. |
| [defect_checks.csv](defect_checks.csv) | One row per opportunity on the six completed standard packets at first intake inspection. Each packet has three applicable opportunities. Record a defect once per failed field check. |

The six completed standard packets were inspected on three applicable opportunities each at first intake inspection.
An attachment defect means a required attachment is missing.
A referral-reason defect means the reason field is blank, and a contact-field defect means the required contact information is missing or invalid.

Report all eight eligible practice packets before forming any restricted calculation. For the completed standard-route exercise, state how you handled the different route and the unresolved packet. Keep one packet as one unit when counting defects, even if more than one of its opportunities fails.
