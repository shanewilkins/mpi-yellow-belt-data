# Riverside AP17 neurology intake

Chapter 24 worked model for affiliated-primary-care referrals from AP17 to
neurology. The map starts at `referral_order` and stops after central intake
records `administrative_completion`. Chapter 26 can map the source event
`admin_complete` to that step ID in the [canonical JSON](riverside-intake.json).

## Check the map against the records

Use the [intake procedure](../../docs/riverside/intake_packet/README.md#observe-and-code-the-handoff),
[referral excerpt](../../docs/riverside/intake_packet/referral_excerpt.csv), and
[activity excerpt](../../docs/riverside/intake_packet/event_excerpt.csv). The
excerpts come from the Riverside 2.0.0 initial extract. Retain events with
`recorded_date` on or before 2025-12-31. For each referral, subtract `order_date`
from the earliest visible `admin_complete` event's `occurred_date`. An episode
with no visible completion stays unresolved.

| Referral | Order date and intake record | Document request and response | First visible administrative completion | Elapsed calendar days |
| --- | --- | --- | --- | ---: |
| `RV2-0084573` | 2025-11-03, `EV00556571` | No request recorded | Occurred Nov. 3, recorded Nov. 6, `EV00556572` | 0 |
| `RV2-0085607` | 2025-11-05, `EV00563337` | Requested `EV00563338`, received `EV00563339` | Occurred Nov. 11, recorded Nov. 12, `EV00563340` | 6 |
| `RV2-0101211` | 2025-12-29, `EV00665731` | No request recorded | Unresolved at cutoff | — |

The stated procedure explains the completeness decision and return to review.
The request records an outgoing handoff. Who at AP17 accepted and was assigned
the work remains open pending access to the practice worklist. The second
referral's document receipt and completion both occurred on Nov. 11. The dates
leave their order within that day open. The third referral remains in the check
sheet, with the question of what happened after intake still open.

The calendar-day interval describes the referral episode. Task processing,
waiting, and setup are unknown and shown as `?` on the map. Clinical review,
authorization, and scheduling fall beyond this model's administrative boundary.

## Regenerate the model artifacts

In the course environment, with Node.js on `PATH`, run these commands from
`models/riverside`. The supplied [SPPM SVG](riverside-intake.svg) is sized to
7.5 × 10 inches for a portrait US Letter page with half-inch margins. The
[swimlane SVG](riverside-intake-swimlane.svg) uses the same page size.
Print at 100% and use this page title as the figure caption. Revision 1.1
shortens display labels while retaining step IDs, roles, routing, and
the measurement boundary.

```sh
flo validate riverside-intake.flo
flo render riverside-intake.flo --diagram sppm --theme print --orientation tb \
  --no-header --no-footer --layout-width 7.5in --layout-height 10in \
  --layout-fit fit-strict --layout-spacing compact --sppm-label-density compact \
  --render-to riverside-intake.svg
flo render riverside-intake.flo --diagram swimlane --theme print --orientation tb \
  --layout-width 7.5in --layout-height 10in --layout-fit fit-strict \
  --typography-scale 0.75 --render-to riverside-intake-swimlane.svg
flo export riverside-intake.flo -o riverside-intake.json
```

FLO 0.5.0 reports `timing-incomplete` for the unmeasured tasks and
`timing-cycle-unsupported` for modeled lead time through the rework loop.
