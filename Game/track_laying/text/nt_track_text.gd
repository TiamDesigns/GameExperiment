class_name NTTrackText
## Text of the track laying test. It loads its own words, so the project settings stay as they are.

const MEDIUM: Font = preload("res://track_laying/text/track_medium.ttf")
const BOLD: Font = preload("res://track_laying/text/track_bold.ttf")

static var _loaded := false


static func load_words() -> void:
	if _loaded:
		return
	_loaded = true
	for locale: String in ["en", "zh"]:
		TranslationServer.add_translation(load("res://track_laying/text/track_text.%s.translation" % locale) as Translation)


static func say(key: String, values: Dictionary = {}) -> String:
	return String(TranslationServer.translate(key)).format(values)


static func swap_language() -> void:
	TranslationServer.set_locale("en" if TranslationServer.get_locale().begins_with("zh") else "zh")


## Lists what is worth knowing about a proposal, most useful first.
static func describe(proposal: NTTrackProposal) -> PackedStringArray:
	var parts := PackedStringArray([
		say("Track.Info.Length", {"m": roundi(proposal.length)}),
		say("Track.Info.Ride", {"s": roundi(proposal.seconds)}),
		say("Track.Info.Rail", {"m": roundi(proposal.rail)})])
	if proposal.bridge > 0.0:
		parts.append(say("Track.Info.Bridge", {"m": roundi(proposal.bridge)}))
	if proposal.rock > 0.0:
		parts.append(say("Track.Info.Rock", {"m": roundi(proposal.rock)}))
	if proposal.dunes > 0.0:
		parts.append(say("Track.Info.Dunes", {"m": roundi(proposal.dunes)}))
	if proposal.hills > 0.0:
		parts.append(say("Track.Info.Hills", {"m": roundi(proposal.hills)}))
	if proposal.unknown_share >= 0.05:
		parts.append(say("Track.Info.Unknown", {"p": roundi(proposal.unknown_share * 100.0)}))
	if proposal.hints > 0:
		parts.append(say("Track.Info.Hints", {"n": proposal.hints}))
	return parts
