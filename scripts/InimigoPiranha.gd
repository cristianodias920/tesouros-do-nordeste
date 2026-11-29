extends EnemyBase
class_name InimigoPiranha
# Piranha da Lagoa de Parnaguá (inimigo novo da Fase 3; espécie predominante no levantamento do IFPI, 2018).
# Fica embaixo d'água; antes de pular, bolhas sobem no lugar (aviso justo); então salta em arco e volta.
# Encostar machuca; dá para pisar nela (de um pulo da canoa) ou derrubar com o chapéu.
@export var altura: float = 230.0     # quanto sobe acima da água
@export var espera: float = 2.2       # tempo embaixo d'água entre um pulo e outro
@export var atraso: float = 0.0       # deslocamento do ciclo (para não pularem juntas)
@export var dx: float = 170.0         # quanto anda no pulo
const AGUA_Y: float = 812.0
const BOLHAS_DUR: float = 0.75
const PULO_DUR: float = 1.2
const ATIVA_DIST: float = 1500.0      # só pula (e faz barulho) com o Zeca perto da lagoa; longe, fica quieta embaixo d'água
var fase_t: float = 0.0
var estado: int = 0                   # 0 embaixo d'água, 1 bolhas (aviso), 2 no ar
var base_x: float = 0.0
var quadros: Array = []
var bolhas: CPUParticles2D
var pulos: int = 0

func _ready() -> void:
	super._ready()
	base_x = global_position.x
	for i in 3:
		quadros.append(load("res://sprites/riacho_frio/piranha_%d.png" % i))
	fase_t = -atraso
	bolhas = CPUParticles2D.new()
	bolhas.amount = 14
	bolhas.lifetime = 0.6
	bolhas.emitting = false
	bolhas.direction = Vector2(0, -1)
	bolhas.spread = 25.0
	bolhas.initial_velocity_min = 60.0
	bolhas.initial_velocity_max = 140.0
	bolhas.gravity = Vector2(0, 80)
	bolhas.scale_amount_min = 5.0
	bolhas.scale_amount_max = 11.0
	bolhas.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	bolhas.emission_rect_extents = Vector2(40, 4)
	var g := Gradient.new()
	g.set_color(0, Color(0.9, 0.98, 1.0, 0.95))
	g.set_color(1, Color(0.7, 0.9, 1.0, 0.0))
	bolhas.color_ramp = g
	bolhas.z_index = 4
	bolhas.top_level = true
	add_child(bolhas)
	_esconder()

func _esconder() -> void:
	visible = false
	collision_layer = 0
	global_position = Vector2(base_x, AGUA_Y + 60.0)

func _physics_process(delta: float) -> void:
	if is_dead:
		return
	if estado != 2 and not _zeca_perto():
		if estado == 1:
			bolhas.emitting = false
		estado = 0
		fase_t = min(fase_t, 0.0)
		return
	fase_t += delta
	match estado:
		0:
			if fase_t >= espera:
				estado = 1
				fase_t = 0.0
				bolhas.global_position = Vector2(base_x - direction * dx * 0.5, AGUA_Y - 6.0)
				bolhas.emitting = true
		1:
			if fase_t >= BOLHAS_DUR:
				estado = 2
				fase_t = 0.0
				bolhas.emitting = false
				visible = true
				collision_layer = 4
				pulos += 1
				AudioManager.play_sfx("splash")
		2:
			var u: float = fase_t / PULO_DUR
			if u >= 1.0:
				estado = 0
				fase_t = 0.0
				direction *= -1.0
				_esconder()
				return
			var x: float = base_x + direction * dx * (u - 0.5)
			var y: float = AGUA_Y + 40.0 - (altura + 40.0) * 4.0 * u * (1.0 - u)
			global_position = Vector2(x, y)
			var vy: float = -(altura + 40.0) * 4.0 * (1.0 - 2.0 * u)
			sprite.flip_h = direction < 0
			sprite.rotation = clamp(vy / 900.0, -0.6, 0.6) * direction   # nariz para cima subindo, para baixo descendo
			sprite.texture = quadros[2] if abs(u - 0.5) < 0.18 else (quadros[1] if u < 0.5 else quadros[0])
			if y < AGUA_Y - 10.0:
				_check_player_contact(delta)

func _zeca_perto() -> bool:
	var p = get_tree().get_first_node_in_group("player")
	if p == null or not p.visible:
		return false
	return abs(p.global_position.x - base_x) < ATIVA_DIST

func no_ar() -> bool:
	return estado == 2
