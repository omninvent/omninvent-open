# Not yet expressible

Eleven of the 161 seeded faults have no case folder.

## The design format has no field for it

Eight real mistakes cannot be written into the design files as they are today. They count as faults in the totals.

| Case | What is wrong | Data that would be needed |
|---|---|---|
| `gap-usb-port-offset` | The USB port on the bought board sits 3 mm from where the model has it | Needs vendor 3D files or measured connector positions in the parts library. Today the opening position is only what the design itself declares. |
| `gap-antenna-covered` | Battery sits right over the antenna | Needs parts to mark where the antenna is and the keep-out zone for metal around it. |
| `gap-button-no-travel` | Button cap has no travel | Needs button openings to declare travel and side clearance, and a sweep of the cap along its press direction. |
| `gap-ribbon-bend` | Display ribbon bent tighter than its minimum radius | Needs ribbon width and minimum bend radius. |
| `gap-snap-fit-weak` | Snap-fit printed so the load runs along the layer lines | Needs snap-fits tagged as features with a load direction, compared with the part's print orientation. |
| `gap-speaker-no-volume` | Speaker with no back volume and no sound holes | Needs the speaker's required back volume and open area, and a way to measure cavity volume. |
| `gap-plug-clearance` | Jumper-wire housings hit the lid once plugged in | Needs each connector to declare the height it occupies once a cable is plugged in. The model only has the bare board. |
| `gap-cap-taller-than-cavity` | An electrolytic capacitor on the board is taller than the cavity, and the model shows a bare board | Needs a populated board outline (vendor 3D file) or at least the height of the tallest component. |

## The files are identical to a control

Three faults produce exactly the same files as a correct control, so no folder is published for them. They also count as faults in the totals.

| Case | What is wrong | Identical to | Why |
|---|---|---|---|
| `fw-flash-doc-empty` | The flashing guide is a single character | `fw-correct` | Prose documents in the base designs are one-character placeholders, so an empty flashing guide looks the same as the correct design. |
| `ev-unverified-doc-empty` | The 'not yet verified' document is one character long | `ev-real-check` | Same reason: the 'not yet verified' document is a placeholder in every case. |
| `pw-no-charger` | Rechargeable Li cell with no charger or protection anywhere | `pw-battery-runtime-right` | The design files are identical to a control. Telling them apart needs the battery chemistry and the charger as explicit parts. |

## Published, but hard to decide from the files

Three faults have a folder under `cases/`, but the format lacks the field that would settle them.

| Case | Data that would be needed |
|---|---|
| `need-height-depth-swapped` | Needs the product's stance as a fixed option (upright, flat, wall, handheld) so it can be compared with the three size numbers. Today it is free text. |
| `plan-invented-datasheet-dim` | Needs each datasheet dimension to carry the document and page, with the original stored in the parts library, so there is something to compare against. |
| `pw-stall-current-omitted` | Needs a load type (motor, servo) and the datasheet stall current in the power table and the parts library. |
