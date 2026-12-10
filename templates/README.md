# Templates

A template is a starting point. It is built on an open design that many people already use, so the hard part is known to work. You pick one and change the enclosure, the layout, the character and the add-ons. The parts that make it work reliably stay fixed.

| Template | Built on | Status |
|---|---|---|
| [Conversational voice core](voice-core-xiaozhi/) | xiaozhi-esp32 (MIT) | spec ready |
| [Walking mini quadruped](quadruped-sesame/) | Sesame Robot (Apache-2.0) | spec ready |
| [E-ink weather display](eink-weather/) | esp32-weather-epd (GPL-3.0) | spec ready |
| [SO-ARM101 companion kit](so-arm101-companion/) | SO-ARM100 (Apache-2.0) | spec ready |

"Spec ready" means the template is fully specified. No finished device made from it is in the showcase yet.

## Add your own template

If you know an open design that works and that people would want to make their own, add it.

1. Copy any folder here and rename it.
2. Fill in `template.json`:

| Field | What to write |
|---|---|
| `id` | The folder name |
| `title` | A plain name for the device |
| `description` | Two or three sentences: what it is and what it does |
| `built_on` | `name`, `url`, `licence` and `pinned` (the release or commit you checked) |
| `you_can_change` | What a person may redesign freely: enclosure, colours, character, add-ons |
| `kept_fixed` | What must stay as it is for the design to keep working: boards, pins, firmware, geometry |
| `change_with_care` | Changes that are possible but need re-checking, with any hard limits (weight, current) |
| `out_of_scope` | Changes this template does not cover |
| `status` | `spec ready`, or `built` once someone has made a device from it |

3. Write a short `README.md` with the same content in sentences.
4. Open a pull request.

A pull request for a template needs:

- a link to the original project and its licence, and the exact version you pinned;
- no code, firmware or CAD copied from that project. Link to it instead;
- for every number in `change_with_care`, where it came from: a datasheet, a measurement, or an estimate;
- a note saying whether you have built the original design yourself.
