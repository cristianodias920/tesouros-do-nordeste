extends CharacterBody2D
class_name CabraSaltitante
# Cabra saltitante de Sigefredo Pacheco: simpática, pula de um lado para o outro no pasto.
# Encostar NÃO machuca — só empurra o Zeca de leve (ou faz quicar se pular em cima).
@export var patrol_distance: float = 240.0
@export var jump_velocity: float = -480.0
@export var hop_speed: float = 175.0
@export var gravity: float = 1250.0

var start_x: float = 0.0
var direction: float = 1.0
var estado: int = 0       # 0 = agachando, 1 = no ar, 2 = pousando
var timer: float = 0.0
var push_cd: float = 0.0
var quadros: Array[Texture2D] = []

@onready var sprite: Sprite2D = $Sprite2D
@onready var push_area: Area2D = $PushArea

func _ready() -> void:
	add_to_group("cabras")
	start_x = global_position.x
	for i in 3:
		quadros.append(load("res://sprites/sigefredo/sig_cabra_%d.png" % i))
	if sprite and quadros.size() == 3:
		sprite.texture = quadros[0]
	timer = 0.35

func _physics_process(delta: float) -> void:
	if push_cd > 0.0:
		push_cd -= delta
	if not is_on_floor():
		velocity.y += gravity * delta
		if estado != 1:
			estado = 1
			if sprite and quadros.size() == 3:
				sprite.texture = quadros[1]
	else:
		if estado == 1:
			# acabou de pousar
			estado = 2
			timer = 0.28
			velocity.x = 0.0
			if sprite and quadros.size() == 3:
				sprite.texture = quadros[2]
		else:
			velocity.x = move_toward(velocity.x, 0.0, 900.0 * delta)
			timer -= delta
			if timer <= 0.0:
				if estado == 2:
					estado = 0
					timer = 0.42
					if sprite and quadros.size() == 3:
						sprite.texture = quadros[0]
				else:
					# pula!
					if abs(global_position.x - start_x) > patrol_distance or is_on_wall():
						direction *= -1.0
					velocity.x = direction * hop_speed
					velocity.y = jump_velocity
					estado = 1
					if sprite and quadros.size() == 3:
						sprite.texture = quadros[1]
	if sprite:
		sprite.flip_h = (direction < 0.0)
	move_and_slide()
	if push_cd <= 0.0 and push_area:
		for b in push_area.get_overlapping_bodies():
			if b is Player:
				_empurrar(b as Player)
				break

func _empurrar(p: Player) -> void:
	push_cd = 0.45
	# Se o Zeca veio por cima, quica alegremente
	if p.velocity.y > 0.0 and p.global_position.y < global_position.y - 40.0:
		p.bounce()
		AudioManager.play_sfx("jump")
		return
	var empurrao: float = -1.0 if p.global_position.x < global_position.x else 1.0
	p.velocity.x = empurrao * 360.0
	p.velocity.y = min(p.velocity.y, -240.0)
	AudioManager.play_sfx("jump")
