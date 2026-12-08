class_name NativeSteamBackend
extends SteamBackend
## Steam through the GodotSteam GDExtension singleton. The singleton is looked
## up at run time, so this script parses in a build that has no extension.

const SINGLETON := "Steam"
## GodotSteam's STEAM_API_INIT_RESULT_OK.
const INIT_OK := 0

var _steam: Object


static func is_present() -> bool:
	return Engine.has_singleton(SINGLETON)


## Refuses in a debug build, and in a release build the Steam client did not
## launch for app_id. A debug export of the Steam preset shares the live app
## id, and a local run of a release export would send its user:// achievement
## record to the developer's account. This is the one call that starts Steam,
## so neither can reach the release achievements, stats or leaderboards.
func start(app_id: int) -> bool:
	if OS.is_debug_build():
		Log.info("steam", "debug build: Steam stays off")
		return false
	if not launched_by_steam(app_id, OS.get_environment("SteamAppId"), OS.get_environment("SteamGameId")):
		Log.info("steam", "not launched by Steam: Steam stays off")
		return false
	_steam = Engine.get_singleton(SINGLETON)
	# Callbacks are pumped by the bridge, not embedded, so a paused scene tree
	# still runs them.
	# GodotSteam 4.21 takes (app_id, embed_callbacks) and returns a
	# Dictionary; an older build has another signature, so check the shape.
	var result: Variant = _steam.call("steamInitEx", app_id, false)
	if not result is Dictionary:
		Log.error("steam", "steamInitEx returned %s, not a Dictionary; this GodotSteam build is not 4.21" % type_string(typeof(result)))
		_steam = null
		return false
	var status := int((result as Dictionary).get("status", -1))
	if status != INIT_OK:
		Log.warning("steam", "Steam did not start (status %d): %s" % [status, (result as Dictionary).get("verbal", "")])
		_steam = null
		return false
	_steam.connect("leaderboard_find_result", _on_find_result)
	_steam.connect("leaderboard_score_uploaded", _on_score_uploaded)
	return true


## True when the Steam client started this process for app_id: it sets
## SteamAppId and SteamGameId for a game it launches, and steam_api reads
## SteamAppId to find the app. A player who starts the binary directly plays
## offline. App id 0 never matches, so a project with no app id stays offline.
static func launched_by_steam(app_id: int, steam_app_env: String, steam_game_env: String) -> bool:
	return app_id != 0 and str(app_id) in [steam_app_env, steam_game_env]


func pump() -> void:
	if _steam != null:
		_steam.call("run_callbacks")


func is_unlocked(api_name: String) -> bool:
	if _steam == null:
		return false
	var state: Variant = _steam.call("getAchievement", api_name)
	return state is Dictionary and bool((state as Dictionary).get("achieved", false))


func set_unlocked(api_name: String) -> bool:
	return _steam != null and bool(_steam.call("setAchievement", api_name))


func store() -> bool:
	return _steam != null and bool(_steam.call("storeStats"))


func get_stat_int(api_name: String) -> int:
	return 0 if _steam == null else int(_steam.call("getStatInt", api_name))


func set_stat_int(api_name: String, value: int) -> bool:
	return _steam != null and bool(_steam.call("setStatInt", api_name, value))


func indicate_progress(api_name: String, current: int, maximum: int) -> bool:
	return _steam != null and bool(_steam.call("indicateAchievementProgress", api_name, current, maximum))


func find_board(board: String) -> void:
	if _steam == null:
		board_found.emit(0, false)
		return
	_steam.call("findLeaderboard", board)


func upload_score(handle: int, score: int, details: PackedInt32Array) -> void:
	# Never handle 0: GodotSteam reads it as "the last board found". A call
	# that cannot go answers at once, so the bridge does not wait out its
	# timeout.
	if _steam == null or handle == 0:
		score_uploaded.emit(handle, false)
		return
	_steam.call("uploadLeaderboardScore", score, true, details, handle)


func set_presence(key: String, value: String) -> bool:
	return _steam != null and bool(_steam.call("setRichPresence", key, value))


func clear_presence() -> void:
	if _steam != null:
		_steam.call("clearRichPresence")


func _on_find_result(handle: int, found: int) -> void:
	board_found.emit(handle, found != 0 and handle != 0)


func _on_score_uploaded(success: int, handle: int, _score: Dictionary) -> void:
	score_uploaded.emit(handle, success != 0)


func open_store(app_id: int) -> bool:
	if _steam == null or not bool(_steam.call("isOverlayEnabled")):
		return false
	# 0: no flag, so the page opens without adding the app to the cart.
	_steam.call("activateGameOverlayToStore", app_id, 0)
	return true


func stop() -> void:
	if _steam != null:
		_steam.disconnect("leaderboard_find_result", _on_find_result)
		_steam.disconnect("leaderboard_score_uploaded", _on_score_uploaded)
		_steam.call("steamShutdown")
		_steam = null
