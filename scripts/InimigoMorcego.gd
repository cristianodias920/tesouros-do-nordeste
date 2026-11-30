extends "res://scripts/InimigoVespa.gd"
# Morcego do subsolo da Fase 3 (Riacho Frio): voa em patrulha como a vespa, com 3 quadros de asa
# (sprites/riacho_frio/amp/morcego_0..2.png; os finais do ChatGPT entram com o mesmo nome).
const QUADROS := ["res://sprites/riacho_frio/amp/morcego_0.png", "res://sprites/riacho_frio/amp/morcego_1.png", "res://sprites/riacho_frio/amp/morcego_2.png"]
const ORDEM := [0, 1, 2, 1]
var asas: Array[Texture2D] = []
var asa_t: float = 0.0

func _ready() -> void:
	super._ready()
	fly_frames = []            # a vespa alterna 2 quadros; o morcego usa os 3 dele
	for q in QUADROS:
		asas.append(load(q))
	sprite.texture = asas[0]
	sprite.scale = Vector2.ONE * (110.0 / asas[0].get_width())

func _process(delta: float) -> void:
	if is_dead or asas.is_empty():
		return
	asa_t += delta
	sprite.texture = asas[ORDEM[int(asa_t / 0.09) % 4]]
