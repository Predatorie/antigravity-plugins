extends Node
## The one place a game talks to Steam. Register it as the SteamBridge
## autoload. It uses GodotSteam when the build carries the "steam" feature
## and the extension is loaded, and the offline backend otherwise. In a debug
## build, or a release build the Steam client did not launch, the GodotSteam
## backend refuses to start (NativeSteamBackend.start), so the bridge stays
## offline.
##
## The bridge keeps no ledger of its own. Steam in offline mode caches an
## unlock for the signed-in account and sends it later; a ledger here could
## not tell two Steam accounts on one PC login apart.
##
## Project settings:
##   steam_bridge/app_id   the Steam app id (0: Steam stays off)
##   steam_bridge/feature  the export feature that turns Steam on ("steam")
## Both honor feature overrides (app_id.demo for a demo's own app), which
## a plain get_setting skips.

const APP_ID_SETTING := "steam_bridge/app_id"
const FEATURE_SETTING := "steam_bridge/feature"
## How often a refused unlock or stat, or a failed store, is tried again.
const RETRY_SECONDS := 10.0
## How long a board call may wait for Steam's answer. A call that fails
## inside Steam never answers.
const BOARD_TIMEOUT := 10.0
## Retry passes a refused stat add gets before it is dropped. Steam loads the
## stats within seconds of the start; an add it still refuses after this has a
## wrong API name, or breaks the stat's Max Change or increment-only rule.
const STAT_RETRIES := 6

## A stat add reached Steam's local cache: the stat went from `before` to
## `value`, so a listener can tell which progress points it passed.
signal stat_changed(api_name: String, value: int, before: int)
## A posted score reached the board, or failed and was dropped.
signal score_posted(board: String, ok: bool)

var _backend: SteamBackend = SteamBackend.new()
var _online := false
## Unlocks Steam refused (stats not loaded yet, or no such API name).
var _pending: Array[String] = []
## Refused names a retry pass has already logged, so each is named once.
var _reported: Dictionary[String, bool] = {}
## Steam's local cache has unlocks the server has not got: the next frame
## stores them, once for the whole batch.
var _store_next := false
## A store failed, so the next retry pass stores again.
var _store_due := false
var _retry_in := 0.0
## Stat adds Steam has not taken yet, oldest first: [api_name, delta, retries].
var _stat_adds: Array[Array] = []
## A refused stat add was logged; cleared once no add is waiting.
var _stats_refused := false
## Board handles Steam has found, by board name.
var _boards: Dictionary[String, int] = {}
## Scores to post, oldest first: {board, score, details}. The first one is
## always in flight, and _post_wait counts down its timeout.
var _posts: Array[Dictionary] = []
var _post_wait := 0.0


func _ready() -> void:
	# Steam needs its callbacks while the game is paused too.
	process_mode = Node.PROCESS_MODE_ALWAYS
	var feature := str(ProjectSettings.get_setting_with_override(FEATURE_SETTING) if ProjectSettings.has_setting(FEATURE_SETTING) else "steam")
	if OS.has_feature(feature) and NativeSteamBackend.is_present():
		# Offline in a debug build or a local run: NativeSteamBackend.start
		# refuses there.
		use_backend(NativeSteamBackend.new())
	elif OS.has_feature(feature):
		# A Steam build without the extension: the platform has no build yet,
		# or the library failed to load.
		Log.warning("steam", "the build has the %s feature but no GodotSteam extension" % feature)
	Log.info("steam", "online" if _online else "offline")


## Swaps the backend and starts it; tests pass a fake one.
func use_backend(backend: SteamBackend) -> void:
	_flush()
	_backend.stop()
	if _backend.board_found.is_connected(_on_board_found):
		_backend.board_found.disconnect(_on_board_found)
		_backend.score_uploaded.disconnect(_on_score_uploaded)
	_backend = backend
	_backend.board_found.connect(_on_board_found)
	_backend.score_uploaded.connect(_on_score_uploaded)
	_pending.clear()
	_reported.clear()
	_store_next = false
	_store_due = false
	_stat_adds.clear()
	_stats_refused = false
	_boards.clear()
	_posts.clear()
	_online = _backend.start(app_id())


## The app id this build starts Steam with, its feature override included.
static func app_id() -> int:
	if not ProjectSettings.has_setting(APP_ID_SETTING):
		return 0
	return int(ProjectSettings.get_setting_with_override(APP_ID_SETTING))


## Opens the Steam overlay on an app's store page. False when Steam is offline
## or the player turned the overlay off: the caller opens the page another way.
func open_store(store_app_id: int) -> bool:
	return _online and _backend.open_store(store_app_id)


## Sends the achievement to Steam. Offline, it does nothing. An achievement
## Steam already has costs no store, and every unlock in one frame shares one
## store. Online, an unlock Steam refuses is tried again every RETRY_SECONDS
## this session.
func unlock(api_name: String) -> void:
	if not _online or api_name in _pending or _try_set(api_name):
		return
	# One warning for a run of refusals: the start mirror can send every id
	# before Steam loads the stats. A retry pass names what Steam still refuses.
	if _pending.is_empty():
		Log.warning("steam", "Steam refused achievement %s (stats not loaded yet, or no such API name); trying again" % api_name)
	_arm_retry()
	_pending.append(api_name)


## Adds delta to an INT stat. Each add is its own write, in order, so a stat's
## Max Change in the dashboard holds. Steam takes no write before it has
## loaded the player's stats; until then the adds wait and are tried again
## every RETRY_SECONDS. Offline, it does nothing.
func add_stat(api_name: String, delta: int) -> void:
	if not _online or delta <= 0:
		return
	_arm_retry()
	_stat_adds.append([api_name, delta, 0])
	_send_stats(false)


## Shows Steam's progress pop-up for an achievement. Offline, it does nothing.
func show_progress(api_name: String, current: int, maximum: int) -> void:
	if _online:
		_backend.indicate_progress(api_name, current, maximum)


## Posts a score to a board, keeping the player's best. Board calls run one
## at a time, since Steam's answer to a find does not name the board; a call
## with no answer in BOARD_TIMEOUT is dropped. score_posted reports each one.
## Offline, it does nothing.
func post_score(board: String, score: int, details := PackedInt32Array()) -> void:
	if not _online:
		return
	_posts.append({"board": board, "score": score, "details": details})
	if _posts.size() == 1:
		_start_post()


## Rich presence; the keys and the tokens they name are set in the dashboard.
## Offline, it does nothing.
func set_presence(key: String, value: String) -> void:
	if _online and not _backend.set_presence(key, value):
		Log.warning("steam", "Steam refused rich presence %s" % key)


func clear_presence() -> void:
	if _online:
		_backend.clear_presence()


func _process(delta: float) -> void:
	if not _online:
		return
	_backend.pump()
	if not _posts.is_empty():
		_post_wait -= delta
		if _post_wait <= 0.0:
			_end_post(false, "Steam did not answer in %d seconds" % int(BOARD_TIMEOUT))
	var retry_now := false
	if _retry_waiting():
		_retry_in -= delta
		if _retry_in <= 0.0:
			_retry_in = RETRY_SECONDS
			retry_now = true
			_take_pending()
			_send_stats(true)
			_report_pending()
	# One store a frame at most, for this frame's unlocks and a due retry alike.
	if _store_next or (retry_now and _store_due):
		_store()


func _exit_tree() -> void:
	if not _posts.is_empty():
		Log.warning("steam", "%d score(s) not posted as the game closed" % _posts.size())
	_flush()
	_backend.stop()
	# A stopped backend takes nothing more; later calls do nothing.
	_online = false


## A last pass before the backend stops, so an unlock from the final frame, a
## refused one Steam would now take, or a failed store still gets its store.
func _flush() -> void:
	if not _online:
		return
	_take_pending()
	_send_stats(false)
	if not (_store_next or _store_due):
		return
	_store_next = false
	_store_due = false
	# The backend stops next, so no retry follows a failure here.
	if not _backend.store():
		Log.warning("steam", "storeStats failed as the Steam backend stopped; this session's unlocks may not reach Steam")


func _retry_waiting() -> bool:
	return _store_due or not _pending.is_empty() or not _stat_adds.is_empty()


## Starts the retry countdown, unless one is already counting down: a new
## failure must not push back the ones waiting.
func _arm_retry() -> void:
	if not _retry_waiting():
		_retry_in = RETRY_SECONDS


## True when Steam holds the achievement or takes it now. One it already held
## needs no store; one it takes now joins the next store.
func _try_set(api_name: String) -> bool:
	if _backend.is_unlocked(api_name):
		return true
	if not _backend.set_unlocked(api_name):
		return false
	_store_next = true
	return true


## Gives Steam each refused unlock again and keeps the ones it still refuses.
func _take_pending() -> void:
	if _pending.is_empty():
		return
	var still: Array[String] = []
	for api_name in _pending:
		if not _try_set(api_name):
			still.append(api_name)
	_pending = still


## Gives Steam each waiting stat add, oldest first. A refused add keeps its
## place, and so do the later adds of the same stat, so their order holds; other
## stats go on. A retry pass counts against each refused add, and one refused
## STAT_RETRIES times is dropped with its stat's later adds, so a dead name
## cannot hold the queue for the session.
func _send_stats(retry_pass: bool) -> void:
	var blocked: Dictionary[String, bool] = {}
	var dropped: Dictionary[String, bool] = {}
	var still: Array[Array] = []
	for add in _stat_adds:
		var api_name: String = add[0]
		if dropped.has(api_name):
			continue
		if not blocked.has(api_name):
			var before := _backend.get_stat_int(api_name)
			var value := before + int(add[1])
			if _backend.set_stat_int(api_name, value):
				_store_next = true
				stat_changed.emit(api_name, value, before)
				continue
			blocked[api_name] = true
			if retry_pass:
				add[2] += 1
				if add[2] >= STAT_RETRIES:
					dropped[api_name] = true
					Log.warning("steam", "Steam still refuses stat %s after %d retries (no such API name, or past its Max Change); its adds are dropped" % [api_name, STAT_RETRIES])
					continue
		still.append(add)
	_stat_adds = still
	if _stat_adds.is_empty():
		_stats_refused = false
	elif not _stats_refused:
		_stats_refused = true
		Log.warning("steam", "Steam refused stat %s (stats not loaded yet, or no such API name); trying again" % _stat_adds[0][0])


## Starts the first post: an upload when its board's handle is known, a find
## first otherwise.
func _start_post() -> void:
	_post_wait = BOARD_TIMEOUT
	var post := _posts[0]
	if _boards.has(post.board):
		_backend.upload_score(_boards[post.board], post.score, post.details)
	else:
		_backend.find_board(post.board)


## A late answer, after its post timed out, never reaches a later post: a new
## find cancels Steam's answer to the find before it, and so does a new upload
## to the upload before it. A find answer is taken only while the first post
## is finding, and an upload answer only with that post's own handle.
func _on_board_found(handle: int, found: bool) -> void:
	if _posts.is_empty() or _boards.has(_posts[0].board):
		return
	if not found:
		_end_post(false, "Steam has no such board")
		return
	var post := _posts[0]
	_boards[post.board] = handle
	_post_wait = BOARD_TIMEOUT
	_backend.upload_score(handle, post.score, post.details)


func _on_score_uploaded(handle: int, ok: bool) -> void:
	if not _posts.is_empty() and _boards.get(_posts[0].board, 0) == handle:
		_end_post(ok, "Steam refused the upload")


func _end_post(ok: bool, why: String) -> void:
	var post: Dictionary = _posts.pop_front()
	if not ok:
		Log.warning("steam", "score %d not posted to %s: %s" % [post.score, post.board, why])
	score_posted.emit(post.board, ok)
	if not _posts.is_empty():
		_start_post()


## Names each achievement Steam still refuses after a retry, once a session:
## by then the stats have had time to load, so a wrong API name is the likely
## cause.
func _report_pending() -> void:
	var fresh: Array[String] = []
	for api_name in _pending:
		if not _reported.has(api_name):
			_reported[api_name] = true
			fresh.append(api_name)
	if not fresh.is_empty():
		Log.warning("steam", "Steam still refuses %d achievement(s) after a retry: %s" % [fresh.size(), ", ".join(fresh)])


## Stores what Steam's local cache holds. A failure warns once and leaves the
## retry pass to store again; the warning repeats only after a store succeeds.
func _store() -> void:
	var failing := _store_due
	_store_next = false
	if _backend.store():
		_store_due = false
		return
	if not failing:
		Log.warning("steam", "storeStats failed; trying again every %d seconds" % int(RETRY_SECONDS))
	_arm_retry()
	_store_due = true
