extends SceneTree
## Plays many trips on preset paths without pictures and prints how they end, as a table for each kind of player:
##   godot --headless -s levels/routes/tools/balance_routes.gd -- <number of lands> <player: RANDOM, HURRIED or THOUGHTFUL>
## Without a player it plays all three. Start one for each player at the same time to finish sooner.

const FIRST_NOSE := 230.0


func _init() -> void:
	var words := OS.get_cmdline_user_args()
	var lands := int(words[0]) if words.size() > 0 else 100
	print("player, arrived, seconds (all rides), closest fog m (median), fights, events, pickups, hungry s, damaged s, fire out s, coal left")
	for player: NTRouteBot.Player in NTRouteBot.Player.values():
		if words.size() > 1 and words[1] != NTRouteBot.Player.find_key(player):
			continue
		var arrived := 0
		var sums := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0])
		var fog: Array[float] = []
		for map_seed in lands:
			var run := NTRouteRun.new(load("res://levels/routes/route_settings.tres") as NTRouteSettings, map_seed)
			var bot := NTRouteBot.new(run, player)
			bot.play(FIRST_NOSE)
			arrived += 1 if run.state == NTTrackRun.State.ARRIVED else 0
			fog.append(bot.least_fog)
			var fights := run.log.filter(func(site: NTRouteSite) -> bool: return site.is_battle()).size()
			var events := run.log.filter(func(site: NTRouteSite) -> bool: return site.event != "").size()
			var values: Array[float] = [run.seconds, fights, events, run.log.size() - fights - events, bot.seconds_hungry, bot.seconds_damaged, bot.seconds_fire_out, run.supplies.coal]
			for index in values.size():
				sums[index] += values[index] / lands
		fog.sort()
		@warning_ignore("integer_division")
		print("%s, %d of %d, %.0f, %.0f, %.1f, %.1f, %.1f, %.0f, %.0f, %.0f, %.1f" % [NTRouteBot.Player.find_key(player), arrived, lands, sums[0], fog[lands / 2], sums[1], sums[2], sums[3], sums[4], sums[5], sums[6], sums[7]])
	quit()
