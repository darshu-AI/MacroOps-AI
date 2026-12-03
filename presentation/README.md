# MacroOps AI final presentation

Open `MacroOps_AI_Final.pptx` in PowerPoint for the editable 15-slide deck and speaker notes. The [outline](outline.md) holds the complete presenter text. Slide 7 uses a genuine browser capture of the local synthetic dashboard taken on December 3, 2026. The capture remains local. Review screenshot and aggregate-data redistribution permissions before sharing the deck.

The build source is `build_deck.mjs`. To regenerate, set `MACROOPS_PRESENTATION_RUNTIME` to the bundled Node modules directory, `MACROOPS_PRESENTATION_SKILL` to the local Presentations skill directory, and `MACROOPS_PRESENTATION_PYTHON` to its Python executable. Run `node presentation/build_deck.mjs`. The build uses the local `presentation/captures/overview.png` and saves private renders and validation diagnostics under `.presentation-build/`. The finalizer expects a new output filename or directory for revisions.
