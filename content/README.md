# Content library (draft)

This is the offline content the app shows. **It is not training data.** The model only picks ids, and the tools return these entries. Everything here is a **draft**: check each entry against a reliable source before the demo.

## What's here

| Folder / file | Count | Used by |
|---|---|---|
| `species.json` + `ascii/species/` | 12 species, 2 pictures each (whole plant + close-up) | `identify`, `species_info` |
| `scenes.json` + `ascii/scenes/` | 10 scene drawings (all variants, plus the layout example) | `draw_scene` |
| `ascii/sprites/` | 7 pieces the renderer combines into a campsite layout | `draw_scene(campsite_layout)` |
| `ascii/direction/` | Compass template and an example | Drawn after `navigate_to` |
| `diagrams.json` + `ascii/diagrams/` | 8 repair, gear and packing diagrams | `search_handbook` → `get_diagram` |

That's 51 pictures in total.

## The species: 6 pairs, a safe one and its dangerous lookalike

| Group | Green or unknown | Red (dangerous lookalike) |
|---|---|---|
| Berries | Bilberry | Deadly nightshade |
| Mushrooms | Chanterelle (**unknown**: mushrooms are never green) | Death cap |
| Roots | Burdock (first-year root) | Poison hemlock |
| Fruits and nuts | Sweet chestnut | Horse chestnut (conker) |
| Grass-like | Wild chives | Death camas |
| Leafy greens | Wild garlic | Lily of the valley |

## Rules for adding content

- Each picture should be at most 72 characters wide.
- Use single-width characters only: ASCII and box-drawing characters, no emoji.
- `{WIND}` and the `{...}` fields in the direction template are filled in by the app.
- **Species:**
  - Every green species needs identification checks and its dangerous lookalikes, and a second person has to verify it.
  - Mushrooms and the carrot family are never green.
  - The pictures should show the feature the checks ask about (crown ring, star behind the berry, the sac at the base, a hollow leaf).
- **Scenes:** every distance shown in a picture has to come from the handbook source.
- **First aid** stays text only, with no pictures.
- **Ids:**
  - New species and diagrams can be added at any time without retraining.
  - New `draw_scene` scenes or variants, `first_aid` cards and `encounter` animals change the tool lists, so they need retraining.
