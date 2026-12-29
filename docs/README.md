# Documentation index

Read these in order if you are new to the repository:

1. [Getting started](GETTING_STARTED.md) — install dependencies, run the fake robot and dashboard, and find the main code.
2. [Architecture](ARCHITECTURE.md) — understand the PC, Pi, video and AI components and how data moves between them.
3. [Task map](TASKS.md) — see which task implemented each part and where its code and tests live.
4. [Testing and validation](TESTING.md) — understand what PC tests prove and what requires real hardware.

Reference documents:

| File | Purpose |
|---|---|
| [design.md](design.md) | Original design plan, protocol contracts, hardware assumptions and test plan |
| [USER_MANUAL.md](USER_MANUAL.md) | Dashboard controls, screen meanings and troubleshooting |
| [PI_FIRST_BOOT.md](PI_FIRST_BOOT.md) | Initial Raspberry Pi setup and probe |
| [MIGRATION.md](MIGRATION.md) | Pi deployment and migration checks |
| [IMPACT.md](IMPACT.md) | Project impact targets and baseline |
| [phase1/](phase1/) | Phase 1 poster |
| [phase2/](phase2/README.md) | Problem context, alternatives and state of the art |
| [report/](report/README.md), [presentation/](presentation/README.md) | Phase 2 report and presentation |
| [tasks/](tasks/) | Implementation notes and test records for individual tasks |
| [REPO_GUIDE_FOR_AI.md](REPO_GUIDE_FOR_AI.md) | Repository-specific instructions for AI coding assistants |

**Which document should I trust?** The source code shows what is implemented. Task cards record what was done and tested for each task. [TESTING.md](TESTING.md) defines evidence levels. [design.md](design.md) records the intended contracts and design assumptions; it is not proof that a feature has been built or measured.
