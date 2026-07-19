# TODO

## Near-term

- [ ] Keep the add-on focused on a file-first Fountain workflow and remove any remaining in-editor editing assumptions from the UI and operators.
- [ ] Add clearer user-facing help text in the panel so first-time users understand the recommended external-editor workflow.

## Whippet 2.0 integration

- [ ] Design the integration boundary between Screenwriter and Whippet 2.0.
  - Define whether Whippet 2.0 will consume imported Fountain text, generated scene data, or both.
  - Decide on the data contract for passing screenplay metadata such as scene headings, characters, and props.
- [ ] Implement a lightweight bridge module that exports screenplay data to a Whippet 2.0-friendly format.
  - Keep the bridge simple and explicit so it can be used as a teaching example.
  - Prefer JSON or a small Python data structure over ad-hoc Blender-specific coupling.
- [ ] Add UI hooks for triggering the export/bridge step from the Screenwriter panel.
- [ ] Document the integration path in the README with a short example workflow.

## Asset manager modularization

- [ ] Break the asset manager into smaller, focused modules so the code stays readable for learners.
  - Split scene setup, material creation, camera rig creation, and object generation into separate helpers or modules.
  - Keep the main operator as a thin orchestrator that explains the workflow rather than implementing every detail inline.
- [ ] Add a small module for parsing and normalization so Fountain extraction and asset naming are easier to test and understand.
- [ ] Add a small module for scene setup and camera/light rigging so the visual stage can be configured independently from the asset generation logic.
- [ ] Add comments and examples at each module boundary so the project continues to serve as a teaching tool.
