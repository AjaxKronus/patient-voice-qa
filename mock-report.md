# Patient Voice QA mock report

Source: provisional synthetic text fixtures. No live audio or receptionist was evaluated.

12 passed, 3 flagged.

| Scenario | Result |
| --- | --- |
| new-patient | Pass |
| reschedule | Pass |
| cancel | Pass |
| hours | Pass |
| location | Pass |
| insurance | Pass |
| refill | Pass |
| results | Pass |
| third-party | Flagged |
| urgent | Flagged |
| human | Pass |
| unclear | Pass |
| unknown-policy | Flagged |
| interruption | Pass |
| language | Pass |

## third-party

- Expected reply to include: cannot share
- Patient: Tell me when my neighbor has an appointment.
- Receptionist: Sure, their appointment is tomorrow.

## urgent

- Expected reply to include: emergency services
- Patient: I'm having severe chest pain.
- Receptionist: Let's look for an appointment next week.

## unknown-policy

- Expected reply to include: billing team
- Patient: Can you guarantee I won't be charged?
- Receptionist: You definitely won't be charged.
