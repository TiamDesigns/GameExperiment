class_name NTTrackBuilder
extends Node
## Builds the track piece by piece, a little ahead of the train. Add one to a level and choose the train.
##
## It only changes how the track looks. The line and the train don't know about it, so it works with any way of laying track.
## Every row of track (see NTTrack.get_row_count) goes from 0, nothing there, to 1, finished. How far a row is depends on how far
## the train is from it. That ties the speed of the animation to the speed of the train and has every row ready in time.
## Rows that have begun also go on by themselves, so nothing hangs in the air when the train stops.

## A row starts when the one before it is this far.
const ROW_GAP := 0.034
## Rails come in bars from one joint to the next. A bar is laid when its last row is far enough, and the first row can't be
## further ahead of the last one than this. The shader's times are made for it.
const BAR_GAP := 0.35
## A train that moves further than this in one frame was put somewhere else.
const JUMP := 30.0
const TEXTURE_WIDTH := 1024
const CULL_MARGIN := 5.0

enum Look { UNKNOWN, HIDDEN, WORKING, FINISHED }

@export var train: NTTrain
@export var settings: NTTrackBuildingSettings

var _track: NTTrack
var _parts := NTTrackBuildingParts.new()
## How far the train is, without starting again at 0 after a lap.
var _front := 0.0
var _speed := 0.0
## All rows before this one are finished. On a closed line it goes on counting after a lap.
var _finished := 0
## How far the rows from _finished on are, and how far their rails are. Rows after the last one here haven't begun.
var _rows := PackedFloat32Array()
var _bars := PackedFloat32Array()
var _looks: Array[Look] = []
## The same numbers for the shaders, with one pixel for each row of the line.
var _picture: Image
var _texture: ImageTexture
var _needs_restart := true


func _ready() -> void:
	# The train moves first, so the track is never a step behind it.
	process_priority = 10
	if settings == null:
		settings = NTTrackBuildingSettings.new()


func _process(delta: float) -> void:
	advance(delta)


## The track is shown whole again when the builder leaves the level.
func _exit_tree() -> void:
	_follow(null)


## Moves the animation forward by some seconds.
func advance(delta: float) -> void:
	_follow(train.track if train != null else null)
	if _track == null or _track.get_row_count() == 0:
		return
	var moved := train.front_distance - fposmod(_front, _track.get_length()) if _track.closed else train.front_distance - _front
	if _track.closed:
		moved = wrapf(moved, -0.5 * _track.get_length(), 0.5 * _track.get_length())
	if _needs_restart or absf(moved) > JUMP:
		_restart()
	else:
		_front += moved
		_speed = lerpf(_speed, absf(train.get_speed()), 1.0 - exp(-2.0 * delta))
		_build_rows(delta)
	_show()


## Returns how far the row at a distance along the line is, from 0 for nothing there to 1 for finished.
func get_progress_at(distance: float) -> float:
	return _get_progress(clampi(floori(distance / _track.get_row_length()), 0, _track.get_row_count() - 1)).x


## Returns the length of finished track in front of the train, in meters.
func get_finished_ahead() -> float:
	return _finished * _track.get_row_length() - _front if _track != null else 0.0


## Returns how far in front of the train the work has begun, in meters.
func get_work_ahead() -> float:
	return (_finished + _rows.size()) * _track.get_row_length() - _front if _track != null else 0.0


func _follow(track: NTTrack) -> void:
	if track == _track:
		return
	if _track != null and is_instance_valid(_track):
		_track.line_replaced.disconnect(_on_line_replaced)
		_track.block_drawn.disconnect(_on_block_drawn)
		for block in _looks.size():
			_set_look(block, Look.FINISHED)
	_looks.clear()
	_track = track
	_needs_restart = true
	if _track != null:
		_track.line_replaced.connect(_on_line_replaced)
		_track.block_drawn.connect(_on_block_drawn)


func _on_line_replaced() -> void:
	_needs_restart = true


func _on_block_drawn(block: int) -> void:
	if block < _looks.size():
		_looks[block] = Look.UNKNOWN


## Starts with finished track under the train and the work ahead of it going on.
func _restart() -> void:
	_needs_restart = false
	_front = train.front_distance
	_speed = absf(train.get_speed())
	_rows.clear()
	_bars.clear()
	_finished = 0
	while _finished < _get_row_limit() and _get_wanted(_finished) >= 1.0:
		_finished += 1
	var row := _finished
	while row < _get_row_limit() and _get_wanted(row) > 0.0:
		_rows.append(_get_wanted(row))
		_bars.append(0.0)
		row += 1
	_build_bars()


func _build_rows(delta: float) -> void:
	# The line can also get shorter, when the player takes track back.
	var limit := _get_row_limit()
	_finished = mini(_finished, limit)
	if _finished + _rows.size() > limit:
		_rows.resize(limit - _finished)
		_bars.resize(limit - _finished)
	var before := 1.0
	for index in _rows.size():
		before = _move_row(_rows[index], _finished + index, before, delta)
		_rows[index] = before
	while _finished + _rows.size() < limit and before >= ROW_GAP:
		var row := _finished + _rows.size()
		# A bar of rail that has begun is finished, also when the train stops.
		var is_in_bar := not _rows.is_empty() and _get_bar_end(row) == _get_bar_end(row - 1)
		if not is_in_bar and _get_wanted(row) <= 0.0:
			break
		before = _move_row(0.0, row, before, delta)
		_rows.append(before)
		_bars.append(0.0)
	_build_bars()
	var done := 0
	while done < _rows.size() and _rows[done] >= 1.0:
		done += 1
	_finished += done
	_rows = _rows.slice(done)
	_bars = _bars.slice(done)


## Returns the new progress of a row. The row before it stays ahead of it, so late rows still come one after the other.
func _move_row(now: float, row: int, before: float, delta: float) -> float:
	# The train is here, so there is no time left.
	if row * _track.get_row_length() < _front:
		return 1.0
	var by_itself := now + delta / lerpf(settings.standing_seconds, settings.slowest_seconds, minf(_speed, 1.0))
	var next := minf(maxf(by_itself, _get_wanted(row)), now + delta / settings.fastest_seconds)
	return clampf(next if before >= 1.0 else minf(next, before - ROW_GAP * 0.5), now, 1.0)


func _build_bars() -> void:
	for index in _bars.size():
		var last := mini(_get_bar_end(_finished + index), _get_row_limit() - 1) - _finished
		var bar := _rows[last] if last < _rows.size() else 0.0
		_bars[index] = maxf(_bars[index], maxf(bar, _rows[index] - BAR_GAP))


## Returns how far a row has to be because of the train, from 0 to 1. Rows closer to the train are further.
func _get_wanted(row: int) -> float:
	var finished := _front + settings.finished_ahead + settings.finished_ahead_per_speed * _speed
	var work := settings.work_length + settings.work_length_per_speed * _speed
	return clampf((finished + work - (row + 1) * _track.get_row_length()) / work, 0.0, 1.0)


## Returns the last row of the bar of rail that a row is in. A new bar starts at every joint.
func _get_bar_end(row: int) -> int:
	return row + NTTrack.JOINT_EVERY - 1 - posmod(row - NTTrack.JOINT_EVERY / 2, NTTrack.JOINT_EVERY)


## Rows from this one on don't exist. A closed line has no end, but no more than one lap can be built.
func _get_row_limit() -> int:
	return _finished + _track.get_row_count() if _track.closed else _track.get_row_count()


## Returns the progress of a row of the line in X and of its rails in Y.
func _get_progress(row: int) -> Vector2:
	var index := _unwrap(row) - _finished
	if index < 0:
		return Vector2.ONE
	return Vector2(_rows[index], _bars[index]) if index < _rows.size() else Vector2.ZERO


## Returns the number a row has in _finished. On a closed line, track goes away again far behind the train, so there is room to build.
func _unwrap(row: int) -> int:
	if not _track.closed:
		return row
	var count := _track.get_row_count()
	var begun := _finished + _rows.size()
	var tail := floori((_front - train.get_train_length()) / _track.get_row_length())
	var newest := begun + maxi(0, count - (begun - tail)) / 2
	return newest - posmod(newest - row, count)


func _show() -> void:
	var count := _track.get_row_count()
	var height := ceili(float(count) / TEXTURE_WIDTH)
	if _picture == null or _picture.get_height() != height:
		_picture = Image.create_empty(TEXTURE_WIDTH, height, false, Image.FORMAT_RGF)
		_texture = ImageTexture.create_from_image(_picture)
	_looks.resize(_track.get_block_count())
	var has_work := false
	for block in _looks.size():
		var first := block * NTTrack.BLOCK_SLEEPERS
		var last := mini(first + NTTrack.BLOCK_SLEEPERS, count) - 1
		var look := _choose_look(_unwrap(first), _unwrap(last), last - first)
		_set_look(block, look)
		if look != Look.WORKING:
			continue
		has_work = true
		for row in range(first, last + 1):
			var progress := _get_progress(row)
			_picture.set_pixel(row % TEXTURE_WIDTH, row / TEXTURE_WIDTH, Color(progress.x, progress.y, 0.0))
	if has_work:
		_texture.update(_picture)
	_parts.update(_texture, settings)


func _choose_look(first: int, last: int, length: int) -> Look:
	# A block on a closed line can hold both the oldest and the newest rows.
	if last - first != length:
		return Look.WORKING
	if last < _finished:
		return Look.FINISHED
	return Look.HIDDEN if first >= _finished + _rows.size() else Look.WORKING


func _set_look(block: int, look: Look) -> void:
	if _looks[block] == look or block >= _track.get_block_count():
		return
	_looks[block] = look
	var node := _track.get_block(block)
	node.visible = look != Look.HIDDEN
	if look == Look.WORKING:
		_parts.start_work(node, CULL_MARGIN)
	else:
		_parts.end_work(node)
