# Godot and Redot projects (GDScript)

Stack reference for [`architect-analysis`](SKILL.md). Its steps say when to read each part.

The names in this file are for Godot 4 and Redot, whose `project.godot` has `config_version=5`.

## Detect

- **In scope when** a `project.godot` is at the scope root, below it or above it, and the scope holds a `.gd` or `.tscn` file outside `.godot/` (the engine's cache).
- **Project root.** The folder that holds `project.godot`. Look at the scope root, then below it, then in the folders above it, and use the first one found. The search above ends with the root folder of the git repository, or with the scope root's parent folder when there is no repository. `res://` paths, autoloads and the input map resolve from the project root, so read `project.godot` and `export_presets.cfg` there. The scope root stays as given, and the doc is written under it. A project root below the scope root does not change the citation root.
- **More than one `project.godot` below the scope root** → each is its own project. Inventory each one.
- **An older project** (no `config_version=5`) → say in the announce step that the grep names are for Godot 4, so the inventory can miss calls.
- **Search excludes:** `.godot/`.
- **Source files, for the small-tree limit:** the `.gd` and `.tscn` files in the scope, outside `addons/` and `.godot/`.
- **The .NET stack in a Godot project:** in the scope only when the scope holds `.cs` files outside `addons/` and `.godot/`. A header or a source file inside an addon does not count.

## Inventory

- **`project.godot`:** name and version; `config/features` (the engine and its version; a Redot project lists `"Redot"`); `run/main_scene`; each `[autoload]` entry in file order; `[editor_plugins]`; the number of `[input]` actions; the renderer; the `gdscript/warnings/*` keys under `[debug]`; each key with a feature-tag suffix (`config/name.demo`).
- **`export_presets.cfg`:** each `[preset.N]` with its `name`, `platform`, `custom_features`, `export_filter`, `include_filter`, `exclude_filter`, `export_path`, `encrypt_pck` and `script_export_mode`. The presets are the build targets.
- **`addons/`:** each addon with the name, version and author in its `plugin.cfg`, or the libraries its `.gdextension` file lists. Say which addons the project wrote and give the evidence. The other addons are dependencies: list them, and do not analyze their code.
- **File types** for the folder map: `.gd`, `.tscn`, `.tres`, `.gdshader`.
- **Scripts:** each `class_name`, and each script that starts with `@tool`.
- **Scenes:** for each `.tscn`, the type of the root node, the script attached to it (`script = ExtResource(...)`) and whether the file has `[connection ...]` entries.
- **Candidate entry points:** the main scene; each autoload script; each editor plugin script; each script that extends `SceneTree` or `MainLoop`, which the engine runs with `-s` or `--script`; the shell scripts that start the engine.
- **Tests:** the test addon (GUT has `addons/gut` and `.gutconfig.json`), the test folders and the script that runs them.
- **External touchpoints, by grep:** `FileAccess`, `DirAccess`, `ConfigFile`, `user://`, `get_var(`, `OS.execute`, `OS.execute_with_pipe`, `OS.create_process`, `OS.shell_open`, `HTTPRequest`, `HTTPClient`, `ENetMultiplayerPeer`, `WebSocketPeer`, `StreamPeerTCP`, `PacketPeerUDP`, `JavaScriptBridge`, `ProjectSettings.load_resource_pack`, `str_to_var`, `bytes_to_var_with_objects`, `Expression`, each `load(` whose path is not a string literal, and each platform SDK singleton (Steam and others).

## Section charters

Much of a Godot project's architecture is outside the `.gd` files. `project.godot` holds the autoloads, the main scene and the input map. `.tscn` files hold the scripts attached to nodes and the signal connections made in the editor. `export_presets.cfg` holds the build targets. All of them are text, so cite them as `path:line` like code.

1. **Projects & dependency graph**: The project file as a table of setting, value and evidence; the export presets as build targets; the addons and extensions with their versions; a folder dependency graph (text or mermaid) of which top-level folder refers to which, from `preload` and `load` paths, `class_name` use and autoload names; tests and tools; orphans (scripts, scenes and resources that nothing refers to); version skew between the engine version in `config/features`, each addon's stated minimum and the tools the repo's scripts need.
2. **Layers & boundary violations**: The intended layering as evidenced by folders and naming (rules / data resources / scenes and UI / autoloads / platform access), and the path by which code reaches each autoload. Then concrete violations: rule code that touches nodes or UI, UI that holds game rules, file or platform access outside the layer that owns it, and classes that hold several jobs. Violations need file:line.
3. **Patterns, idioms & tech stack**: Engine and version; typing discipline (the warning keys, typed and untyped declarations); how a dependency reaches code (autoload, `class_name`, `preload`, a value passed in); signals against direct calls, and where signals are connected (code or `.tscn`); how screens are built (scenes or code); `Resource` classes and `.tres` data; persistence; error handling and logging (`push_error`, `assert`, return values); `await` usage; node lifetime and freeing (`queue_free`); randomness; input; audio; the test framework; the conventions the repo's hooks enforce. The section a new contributor reads to write code that matches.
4. **Entry points & data flow**: Boot (the main scene and the autoloads in their order); how the game changes scene or screen, as a state machine when it is one; the main loop of play; where data enters and leaves (`res://` content, `user://` saves and settings, network, platform SDK); the lifecycle of the significant in-memory state; the headless tool entry points.
5. **Security & risk posture**: Architectural posture only: each call site of the external touchpoints in the inventory; the files in `user://` that a player can edit, and how the game reads them back; `load()` calls with a computed path; processes and URLs the game or its tools open; where the platform SDK starts and what gates it; how demo, debug and release builds keep their data apart; what each export preset packs and leaves out, and its `encrypt_pck` and `script_export_mode` values; third-party binaries; credentials in tool scripts; which of these risks a check or a test in the repo guards, by name. Give each call site as a fact with its citation. The section covers structural risk. It is no CWE-by-CWE vulnerability scan.
