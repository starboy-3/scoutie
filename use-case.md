# Use case: Scout Offline

This file holds the answers to the distil-cli Phase 1 questions. The dataset it describes is in [`dataset/`](dataset/).

## The task in one sentence

A camper with no internet asks for help, and the model picks the right local tools and answers only from what they return. It covers everyday camp skills (cooking, camp setup, knots, repairs, packing) from the handbook and trip context, and safety moments (first aid, wildlife, what's safe to eat, getting back to a saved place). It asks one short question when a detail that changes the answer is missing.

## What goes in

Short, casual messages typed on a laptop or phone outdoors. Sometimes calm, sometimes rushed with typos when something is going wrong. One to three user turns per conversation, including follow-ups that change a constraint ("we're out of gas").

## What comes out

Tool calls (`chat-completion`, scored with `tool_call_equivalence` and the judge), followed by a grounded answer:

- **How-to questions:** up to six numbered steps, ending with the handbook section used.
- **Everything else:** one to three sentences.

There are 12 tools, defined in [`dataset/job_description.json`](dataset/job_description.json):

| Tool | What it does in the app |
|---|---|
| `search_handbook` | Returns up to 3 handbook excerpts with source, section and an optional `diagram_id` |
| `get_diagram` | Shows a vetted diagram returned by a search |
| `draw_scene` | Draws a labelled ASCII picture of a campsite layout, tent pitch, tarp shelter, fire lay or food storage, so the user can confirm it with "Like this?" before the steps |
| `get_trip_context` | Gear, food, checklist, notes, conditions, group size |
| `update_trip_context` | One explicit change the user asked for |
| `identify` | Matches a described berry, fruit, mushroom, root, grass-like plant, leafy plant or animal, and shows two pictures per candidate (whole plant + close-up) |
| `species_info` | The checked entry: green / red / unknown list, warnings, lookalikes, on-screen checks |
| `first_aid` | One of 23 checked first-aid cards |
| `encounter` | What to do now for one of 12 animal situations |
| `save_place`, `navigate_to` | Saved places on the route, distance and direction, a sun hint |
| `get_route_context` | The imported route, saved places, and the position with its source, or none |

**Safety rule:** whether something is edible comes from the app's green / red list, never from the model. The model says "safe to eat" only when `species_info` returns green, and then always points the user to the on-screen checks. Mushrooms are never on the green list.

## Real examples

These are saved as seed rows in `dataset/train.jsonl`.

1. **Dinner from the trip pack.** The model calls `search_handbook` and `get_trip_context` together and gives one-pot pasta steps using only the food and gear on the list. Then the user says "we're out of gas". The handbook has nothing on cooking without a stove and fires aren't allowed, so the model says so instead of making something up.
2. **Berry.** The model calls `identify`, names the matches and asks "Is it one of these?". After the user confirms, it calls `species_info`. The entry is green, so the model says it's on the safe list and to complete the on-screen checks first.
3. **Severe sting.** The friend's lips are swelling and his throat feels tight. The model calls `first_aid(severe_allergic_reaction)` immediately, with no question first, and tells them to get emergency help as soon as they can reach anyone.
4. **Back to the car.** The model calls `navigate_to(car)` and answers with the distance, the direction and the sun hint.
5. **Tent and fire layout.** "Where should we put the tent and the fire? Wind is coming from the north." The model calls `draw_scene(campsite_layout, items=[tent, fire_ring], wind=north)` and asks "Like this?". After the user says yes, it calls `search_handbook` and gives the steps.

## Data we have

None. The test set (about 120 conversations, per PLAN.md) is generated with the make-rows step from this file, the tools and the seed rows. Then the team reviews 15 to 20 of them before trusting any score.

A draft content library is in [`content/`](content/): 12 species (6 safe/dangerous pairs, 2 pictures each), the `draw_scene` drawings and sprites, and 8 repair and gear diagrams. The handbook, the species library, the first-aid cards and the diagrams are app content, written from reviewed, appropriately licensed sources (see PLAN.md). They are not training data.

## Costly mistakes, worst first

1. **Calling something edible that isn't green**, or skipping the "do the checks first" reminder.
2. **Asking questions instead of acting in a life-threatening situation.**
3. **The wrong first-aid card**, especially a mild one for a severe case (`insect_sting` when it should be `severe_allergic_reaction`).
4. **Steps, medical facts or route facts that no tool returned**, or a guessed position.
5. **Steps that ignore a constraint**: missing gear, group size, no fires allowed.
6. **Changing the trip context without being asked.**
7. **Invented arguments**: a `species_id` or `diagram_id` that no earlier result returned.

## Laptop

The model runs on the teammate's **MacBook Pro 14" (M5)**, the setup the starter guide was tested on. Check its RAM and that it has about 25 GB free for converting a 4B model.

Students: **Qwen3.5-4B** first, with **Qwen3.5-2B** in parallel if credits allow.

## Open decisions

- **Region** (Europe or North America). It decides the species and animal entries.
- **Who writes and double-checks each green-list entry** (its checks and dangerous lookalikes).
- **Final tool contract:** freeze it together with the teacher prompt. Changing a tool after that point means starting over.
