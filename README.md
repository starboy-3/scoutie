<img src="docs/images/scoutie-logo.svg" width="96" height="96" alt="scoutie logo">

# scoutie

**Practical know-how, one conversation at a time.**

scoutie is a small AI companion that explains how to build, fix and cook things—with clear steps and ASCII diagrams. Tell it what you have, ask a question, and work through the problem together.

Built for **BIG BERLIN HACK**, using Distil Labs to fine-tune **Qwen3.5-4B**.

![scoutie's dark messaging interface with a real tent-pole repair conversation](docs/images/scoutie-app.png)

## What it does

- **Teaches practical skills:** camping, shelters, cooking, fire, gear repairs, roadside problems and water treatment.
- **Draws explanations:** text diagrams show how parts fit together, alongside instructions.
- **Keeps the conversation going:** follow up, change your materials or ask for a simpler explanation.
- **Feels like messaging:** a dark iMessage-inspired interface, casual voice, saved chats, search and copy.

### See it explain a repair

> “How do I center a repair sleeve over a clean broken tent pole? I have the matching sleeve and duct tape. Show a simple ASCII sketch.”

![Actual model reply combining a labeled ASCII diagram with repair instructions](docs/images/scoutie-conversation.png)

Screenshots show real replies from the demo model, not scripted responses.

## Training result

Teacher-generated examples → independent review → fine-tuning → evaluation on the same frozen test set.

| Best run · Qwen3.5-4B | Result |
|---|---:|
| Reviewed training conversations | 569 |
| Base judge score | 42.75 |
| Fine-tuned judge score | **86.50** |
| Absolute lift | **+43.75 points** |

[Best model on Distil](https://app.distillabs.ai/slms/ae290004-375e-4193-8b05-4952b27cd2d8) · [Metrics](model-training/it5-qwen3.5-4b/output/metrics.json) · [Training details](training-status.json)

Scores come from 16 synthetic development conversations / 20 evaluated turns, not factual accuracy. The app currently serves iteration 4; iteration 5 has the highest measured lift and awaits answer review.

## Run it

**Python backend + HTML/CSS/JavaScript frontend + Distil cloud inference.** No frontend build step.

1. Install Python 3.10+ and sign in with the [Distil CLI](https://github.com/distil-labs/hackathon).
2. Configure an active deployment in [app.json](deployment/scout-best/app.json) and store its linked key in `.secrets/scout-demo.json` as `{"secret":"YOUR_LINKED_KEY"}`. Credentials are excluded from Git.
3. Start the app:

```sh
python3 app/server.py
```

Open **http://127.0.0.1:8765**.

**Offline is the target; the current demo needs internet.** Chats are saved in your browser and sent to Distil when requesting a reply. Cloud deployments expire after six hours or one idle hour; the saved configuration needs a fresh deployment when expired. Fully local inference is not yet verified.

## Security

Aikido's final report shows **0 open vulnerabilities**, with 10 pre-existing ignored findings recorded separately. [Report screenshot](security/aikido/final-open-issues.png) · [Fixes and scope](security/aikido/result.json)
