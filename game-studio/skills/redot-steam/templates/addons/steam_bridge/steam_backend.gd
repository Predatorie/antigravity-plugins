class_name SteamBackend
extends RefCounted
## What the bridge needs from Steam. This base is the offline backend: every
## call does nothing, so a build without Steam (web, a DRM-free store, a test
## run) runs the same game code.

## Answers find_board. Steam's answer does not name the board, so the bridge
## has one board call in flight at a time.
signal board_found(handle: int, found: bool)
## Answers upload_score.
signal score_uploaded(handle: int, ok: bool)


## True when Steam is running and the game is signed in through it.
func start(_app_id: int) -> bool:
	return false


## Runs Steam's callbacks; the bridge calls it each frame.
func pump() -> void:
	pass


func is_unlocked(_api_name: String) -> bool:
	return false


## Marks the achievement in Steam's local cache; store() sends it.
func set_unlocked(_api_name: String) -> bool:
	return false


func store() -> bool:
	return false


## An INT stat from Steam's local cache; 0 before Steam has loaded the stats.
func get_stat_int(_api_name: String) -> int:
	return 0


## Writes an INT stat to Steam's local cache; store() sends it. False until
## Steam has loaded the stats, for an unknown name, and for a value an
## increment-only stat refuses.
func set_stat_int(_api_name: String, _value: int) -> bool:
	return false


## Steam's progress pop-up for an achievement.
func indicate_progress(_api_name: String, _current: int, _maximum: int) -> bool:
	return false


## Asks Steam for a board's handle; board_found answers.
func find_board(_board: String) -> void:
	pass


## Posts a score to the board with this handle, keeping the player's best;
## score_uploaded answers.
func upload_score(_handle: int, _score: int, _details: PackedInt32Array) -> void:
	pass


func set_presence(_key: String, _value: String) -> bool:
	return false


func clear_presence() -> void:
	pass


## Shows the app's store page in the Steam overlay; false when it cannot.
func open_store(_app_id: int) -> bool:
	return false


func stop() -> void:
	pass
