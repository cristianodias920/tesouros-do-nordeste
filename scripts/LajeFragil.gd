extends StaticBody2D
# Laje fina de folhelho (subsolo da Fase 3): aguenta um instante. Quando o Zeca pisa, treme,
# cai (sem colisão) e volta depois de alguns segundos.
@export var largura: float = 200.0
@export var tempo_aguenta: float = 0.55
@export var tempo_volta: float = 3.0
@export var textura: Texture2D
var forma: CollisionShape2D
var visual: Sprite2D
var estado: int = 0          # 0 firme, 1 tremendo, 2 caída
var t: float = 0.0
var area: Area2D

func _ready() -> void:
	add_to_group("lajes_frageis")
	collision_layer = 1
	collision_mask = 0
	forma = CollisionShape2D.new()
	var r := RectangleShape2D.new()
	r.size = Vector2(largura, 28)
	forma.shape = r
	forma.position = Vector2(largura * 0.5, 14)
	forma.one_way_collision = true
	add_child(forma)
	visual = Sprite2D.new()
	visual.texture = textura if textura else load("res://sprites/riacho_frio/amp/laje_folhelho.png")
	visual.centered = false
	visual.region_enabled = true
	visual.region_rect = Rect2(0, 0, largura, 34)
	visual.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	add_child(visual)
	area = Area2D.new()
	area.collision_layer = 0
	area.collision_mask = 2
	var fa := CollisionShape2D.new()
	var ra := RectangleShape2D.new()
	ra.size = Vector2(largura - 10, 16)
	fa.shape = ra
	fa.position = Vector2(largura * 0.5, -8)
	area.add_child(fa)
	add_child(area)
	GameManager.player_respawned.connect(_restaurar)

func _process(delta: float) -> void:
	match estado:
		0:
			for b in area.get_overlapping_bodies():
				if b is Player and (b as Player).is_on_floor():
					estado = 1; t = 0.0
					AudioManager.play_sfx("cristal_trinca")
		1:
			t += delta
			visual.position = Vector2(randf_range(-3, 3), randf_range(-2, 2))
			if t >= tempo_aguenta:
				estado = 2; t = 0.0
				forma.set_deferred("disabled", true)
				AudioManager.play_sfx("cristal_quebra")
		2:
			t += delta
			visual.position.y += 600.0 * delta
			visual.modulate.a = max(0.0, 1.0 - t * 1.5)
			if t >= tempo_volta:
				_restaurar()

func _restaurar() -> void:
	estado = 0; t = 0.0
	visual.position = Vector2.ZERO
	visual.modulate.a = 1.0
	forma.set_deferred("disabled", false)
