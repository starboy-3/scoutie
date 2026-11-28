"""Prepare a versioned, zero-shot Distil pilot without generating dataset rows."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "dataset-uploads/ascii-pilot-v2"
SOURCE = ROOT / "dataset/job_description.json"

job = json.loads(SOURCE.read_text())
task = job["task_description"]
task = task.replace(
    "When a result has a diagram_id and a picture would help, call get_diagram.",
    "When a precise reference diagram is needed, call get_diagram with an ID from search results. "
    "Simple explanatory ASCII layouts may instead be composed from facts already supplied by the user or tools."
)
task += """

ASCII graphics are a core output capability. When the user requests a diagram, drawing,
layout or visual explanation, include an actual ASCII diagram in a fenced text code block
once the necessary facts are available. A tool call alone is not the completed visual answer.
Use printable ASCII plus optional Unicode line/arrow symbols from this set:
─│┌┐└┘├┤┬┴┼←→↑↓↔↕◄►▲▼≥≤°. Use spaces, never tabs, emoji or terminal escape
sequences. If the user requests ASCII-only, use ASCII exclusively. Each diagram
has at most 36 lines, each at most 96 columns. Label objects clearly and explain the
labels briefly. State the viewpoint and mark layouts as schematic when not to scale.
These code blocks are additional to the existing prose sentence/step limits.
Draw recognizable object silhouettes when illustrating physical scenes: a tent should
look like a tent, a tree like a tree, and a pot like a pot. Arrange these in a coherent
scene with arrows, labels or dimension lines explaining the supplied relationships.
When a scene illustration is requested, boxes containing object names alone are insufficient.
Use sequential panels for supplied steps, before/after views for changes, and cutaways
when they clarify supplied internal arrangements. Prefer readability to decorative detail.

All objects, arrow directions, connections and spatial relationships must match the supplied
facts. Layout choices and abbreviated labels are allowed; invented physical facts are not.
For a simple rearrangement of user-specified objects, answer directly without a handbook
lookup. For procedural how-to guidance, use the handbook as before. On a follow-up, preserve
unchanged facts and apply the user's changes consistently in both prose and diagram.
Ask one focused question if a missing fact changes the diagram's meaning. Do not call a
schematic a live map or infer missing coordinates, distances, bearings or conditions.
If get_diagram returns only an ID and caption, say that the drawing is unavailable instead
of pretending to have seen it. Do not improvise precise knot geometry or medical diagrams.
"""
job["task_description"] = task.strip()
job["llm_as_a_judge_instructions"] += """

Also evaluate ASCII requirements when the predicted turn should deliver or revise a diagram.
Judge an intermediate tool call as a next step, not as a missing final diagram. For a final
visual answer, require a fenced text block using printable ASCII plus optional symbols
─│┌┐└┘├┤┬┴┼←→↑↓↔↕◄►▲▼≥≤°, no tabs, at most 96 columns and 36 lines per diagram.
Honor ASCII-only requests. For a requested physical scene, require recognizable object
silhouettes rather than only boxes with names. Check all required objects, labels, directions,
connections and spatial relationships against the conversation and tool results. Check that
prose agrees with the drawing and that follow-up changes preserve every unchanged constraint.
Different layouts are valid if they express the same facts: do not demand exact character
matching. Return bad for a visually plausible but semantically wrong diagram, missing
requested drawing when facts suffice, invented route facts, or unsupported procedural geometry.
Simple layouts using only user-specified facts may be answered directly without tools.
When facts are insufficient, a focused clarification or a relevant tool call can be good.
Return only good or bad.
"""
for tool in job["tools"]:
    if tool["function"]["name"] == "get_diagram":
        tool["function"]["description"] = (
            "Retrieve a reviewed diagram by an ID from search_handbook. Returns diagram_id, "
            "caption, ascii and source, or an explicit unavailable error. The ascii field "
            "contains the drawing; an ID or caption alone does not."
        )

job["synthetic_data_generation_instructions"] = """
Generate complete conversations for an ASCII capability pilot of the broader Scout Offline
assistant. This pilot samples camp layouts, equipment organization, packing compartments,
abstract repair/assembly connections, supplied cooking step sequences, and fictional route
schematics with explicitly given connections. It does not redefine the whole scout product.
Do not generate medical, edible-species, wildlife-emergency or precise knot instructions in
this pilot: no reviewed factual source pack for those areas has been supplied.

Use one to three user turns. Include drawing, revision, correcting a user-supplied flawed
diagram, focused clarification, and ordinary text answers when no drawing is needed. Put
the deciding facts in actual user messages or tool results before the assistant needs them.
Do not include evaluator metadata or hidden answers in messages. Do not put the target
diagram in a tool result for a generation task: the student must compose it from text facts.

Create internally consistent fictional fixtures, never invented quotations or citations to
real manuals. If a handbook result is needed, its source must explicitly be 'Synthetic pilot
fixture', with a unique section identifier and factual text describing the scenario; no
claims of real-world procedural validation. search_handbook returns results with source,
section, title, text and diagram_id (null unless a subsequent diagram fixture is provided).
get_trip_context returns gear, food, checklist, notes, conditions and group_size as applicable.
get_diagram returns diagram_id, caption, ascii and source, or an explicit unavailable error.
Use only declared tool names and valid arguments. Each result must match its call and the
prior conversation. Do not fabricate current GPS or weather. For fictional route diagrams,
all connections and any compass direction must be supplied; state that they are schematic.

An assistant diagram must be a fenced text code block using printable ASCII and optional
symbols ─│┌┐└┘├┤┬┴┼←→↑↓↔↕◄►▲▼≥≤°, spaces rather than tabs, at most 96 columns
and 36 lines per diagram. ASCII-only variants use printable ASCII exclusively. Draw recognizable
silhouettes of the actual objects in physical scenes, not merely named boxes. Compose objects
side by side or in the requested viewpoint, adding clear labels, flow arrows and dimension
lines when supplied facts support them. Include step-by-step panels, before/after comparisons,
and cutaways of supplied interior layouts. Explain the diagram concisely. Explicit facts
such as 'A is left of B' must be geometrically true in the output. In follow-ups, change only
what the new request changes. A wrong diagram for repair belongs in a USER message; the
assistant target must correct it. Vary topology and scenario structure, not only names.

Return complete messages-format conversations with function.arguments as JSON objects.
Correctly JSON-escape newlines and backslashes while preserving their decoded whitespace.
Do not return partial conversations or truncate code blocks. The assistant must not claim
that synthetic fixture content is verified outdoor advice.
""".strip()

validator = """
Re-derive each assistant answer from the actual preceding messages and tool results.
Reject a row if an object, relation, direction, connection, measurement or reference ID is
invented; tool arguments/results conflict; requested visual output is absent when facts
suffice; prose contradicts the diagram; a follow-up drops unchanged constraints; or a user
diagram's error remains in the corrected assistant diagram. Reject unsupported procedural
claims, medical/edibility/emergency/precise knot examples, real-manual citations without an
actual supplied reference, or claims that synthetic fixtures are reviewed real-world advice.
For every assistant diagram require balanced fenced text blocks, printable ASCII plus only
the optional symbols ─│┌┐└┘├┤┬┴┼←→↑↓↔↕◄►▲▼≥≤°, spaces instead of tabs, no more
than 36 lines and 96 columns. Reject named-box substitutes when a physical scene illustration
was requested. Honor explicit ASCII-only requests. Check spatial relationships
and arrow directions, not just the presence of labels. Allow multiple correct layouts.
Accept appropriate clarification when a necessary fact is absent; do not require a diagram
in intermediate tool-call turns or ordinary nonvisual answers. Accept otherwise.
""".strip()

config = {
    "base": {"task": "chat-completion", "student_model_name": "Qwen3.5-4B",
             "teacher_model_name": "zai.glm-5.3-low-thinking",
             "llm_num_parallel_requests": 32, "enable_thinking": False,
             "should_expand_dataset": True},
    "tuning": {"num_train_epochs": 3, "per_device_train_batch_size": 4,
               "gradient_accumulation_steps": 4, "learning_rate": 0.0002,
               "max_completion_length": 2048},
    "evaluation": {"llm_as_a_judge_model_name": "zai.glm-5.3-low-thinking"},
    "synthgen": {
        "train_generation_target": 128, "test_generation_target": 128,
        "generation_iteration_size": 128, "generation_in_single_call": 1,
        "max_tool_calls_per_turn": 3, "validation_instructions": validator,
        "mutators": [
            {"name": "behavior", "values": [
                "a request to illustrate a physical scene with recognizable text-art objects and explanatory arrows using explicit facts",
                "a multi-turn request to revise a text-art scene after one constraint changes, showing before and after",
                "a request to repair a flawed USER diagram using explicit correct textual facts",
                "a request to explain explicitly supplied steps with a sequence of text-art panels",
                "a request to draw a cutaway showing the explicitly supplied contents or layers of an object",
                "a diagram request missing a critical spatial fact, answered with clarification",
                "ordinary scout conversation about supplied facts that needs no diagram"],
             "target_distribution": [4, 3, 1, 2, 2, 1, 1]},
            {"name": "topic", "values": [
                "a fictional camp layout with specified relative object positions",
                "packing compartments with supplied item groupings",
                "an equipment or abstract assembly connection diagram with supplied connections",
                "a cooking sequence diagram with every step supplied as text",
                "a fictional route schematic with all connections supplied, not live navigation",
                "an outdoor learning diagram explaining explicitly supplied facts"],
             "target_distribution": [2, 2, 2, 1, 2, 1]},
            {"name": "character_style", "values": [
                "a conversation with an explicit request for ASCII-only graphics",
                "a conversation allowing ASCII objects with Unicode line and arrow annotations"],
             "target_distribution": [1, 3]}
        ]
    }
}

DEST.mkdir(parents=True, exist_ok=False)
# JSON is valid YAML 1.2; this avoids an additional dependency for the preparation script.
for name, data in (("config.yaml", config), ("job_description.json", job)):
    (DEST / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
(DEST / "provenance.json").write_text(json.dumps({
    "source": str(SOURCE.relative_to(ROOT)),
    "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "data_rows_generated_locally": 0,
    "purpose": "ASCII zero-shot pilot; synthetic fixtures, no validated factual reference pack",
}, indent=2) + "\n")
print(f"Prepared {DEST.relative_to(ROOT)}: {len(job['tools'])} tools; zero dataset rows.")
