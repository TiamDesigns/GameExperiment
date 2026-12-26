class_name NTCoalText
## Loads this feature's words. It can go once they are listed in the project settings with the other text.

static var _loaded := false


static func load_words() -> void:
	if _loaded:
		return
	_loaded = true
	for language: String in ["en", "zh"]:
		TranslationServer.add_translation(load("res://coal/text/coal_text.%s.translation" % language) as Translation)
