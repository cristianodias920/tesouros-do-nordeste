extends Node2D
class_name Canoa
# Canoa da lagoa (mecânica nova da Fase 3). Fica parada no cais; o Zeca embarca encostando nela
# (ou caindo de um pulo em cima). Se estiver montado, desce e o Faísca espera no cais, em terra.
# Na canoa o Zeca rema na horizontal (setas/A-D), pula com Espaço/W e o chapéu continua funcionando.
# A canoa vai sempre por baixo dele (o piso dela vale na lagoa toda enquanto ele está embarcado).
# Ao pisar na margem (cais ou margem oposta) ele desembarca e a canoa espera ali.
signal embarcou
signal desembarcou(margem: String)

@export var x0: float = 14500.0       # começo da água (fim do cais)
@export var x1: float = 19500.0       # fim da água (começo da margem oposta)
@export var deck_y: float = 780.0     # pés do Zeca dentro da canoa (mesma altura do chão do cais)
@export var faisca_cais_x: float = 14330.0
@export var faisca_margem_x: float = 19760.0
const LARG: float = 330.0
const VEL_SEGUE: float = 1400.0

var zeca: Player = null
var embarcado: bool = false
var lado: int = 0                    # 0 = cais, 1 = margem oposta
var sprite: Sprite2D
var remo: Sprite2D
var piso: StaticBody2D
var piso_forma: CollisionShape2D
var t: float = 0.0
var vezes: int = 0
var faisca_espera: Node2D = null
var aviso: Label

func _ready() -> void:
	add_to_group("canoa")
	sprite = Sprite2D.new()
	sprite.texture = load("res://sprites/riacho_frio/canoa.png")
	var e: float = LARG / sprite.texture.get_width()
	sprite.scale = Vector2(e, e)
	sprite.z_index = 3
	add_child(sprite)
	remo = Sprite2D.new()
	remo.texture = load("res://sprites/riacho_frio/remo.png")
	remo.scale = Vector2.ONE * (150.0 / remo.texture.get_height())
	remo.offset = Vector2(0, -remo.texture.get_height() * 0.25)
	remo.z_index = 5
	remo.visible = false
	add_child(remo)
	aviso = Label.new()
	aviso.text = "Canoa! Encoste para embarcar"
	aviso.add_theme_font_size_override("font_size", 26)
	aviso.add_theme_color_override("font_color", Color(1, 0.96, 0.8))
	aviso.add_theme_color_override("font_outline_color", Color(0.2, 0.1, 0.03))
	aviso.add_theme_constant_override("outline_size", 7)
	aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	aviso.size = Vector2(420, 36)
	aviso.position = Vector2(-210, -130)
	add_child(aviso)
	# piso invisível da lagoa (só enquanto o Zeca está embarcado)
	piso = StaticBody2D.new()
	piso.collision_layer = 1
	piso.collision_mask = 0
	piso_forma = CollisionShape2D.new()
	var r := RectangleShape2D.new()
	r.size = Vector2(x1 - x0 + 40.0, 20.0)
	piso_forma.shape = r
	piso_forma.one_way_collision = true
	piso_forma.disabled = true
	piso.add_child(piso_forma)
	get_parent().add_child.call_deferred(piso)
	piso.position = Vector2((x0 + x1) * 0.5, deck_y + 10.0)
	piso.top_level = true
	_estacionar(0)
	GameManager.player_respawned.connect(_reposicionar)
	GameManager.continuou_do_checkpoint.connect(_reposicionar.call_deferred)

func _y_casco() -> float:
	return deck_y + 24.0

func _estacionar(margem: int) -> void:
	lado = margem
	var x: float = x0 + LARG * 0.5 + 10.0 if margem == 0 else x1 - LARG * 0.5 - 10.0
	global_position = Vector2(x, _y_casco())
	remo.visible = false
	aviso.visible = vezes == 0 and margem == 0

func _process(delta: float) -> void:
	t += delta
	if zeca == null or not is_instance_valid(zeca):
		zeca = get_tree().get_first_node_in_group("player") as Player
		if zeca == null:
			return
	# balanço na água
	sprite.rotation = sin(t * 1.6) * 0.025
	sprite.position.y = sin(t * 2.1) * 3.0
	if embarcado:
		_remando(delta)
	else:
		_ver_embarque()

func _ver_embarque() -> void:
	if zeca.viajando or zeca.afogando or GameManager.is_level_ended or not zeca.visible:
		return
	var dx: float = zeca.global_position.x - global_position.x
	var dy: float = zeca.global_position.y - deck_y
	var perto: bool = abs(dx) < LARG * 0.5 + 40.0 and dy > -260.0 and dy < 30.0
	if not perto:
		return
	# embarca andando para dentro da canoa (no chão do cais/margem) ou caindo em cima dela
	var entrando: bool = (lado == 0 and dx > -LARG * 0.5 - 20.0) or (lado == 1 and dx < LARG * 0.5 + 20.0)
	if (zeca.is_on_floor() and entrando) or (zeca.velocity.y > 0.0 and dy > -120.0):
		embarcar()

func embarcar() -> void:
	if embarcado:
		return
	if zeca.is_mounted:
		zeca.dismount_scared(0.0, false)
	_faisca_espera(lado)
	embarcado = true
	vezes += 1
	zeca.canoa = self
	piso_forma.set_deferred("disabled", false)
	zeca.global_position = Vector2(global_position.x, deck_y)
	zeca.velocity = Vector2.ZERO
	remo.visible = true
	aviso.visible = false
	AudioManager.play_sfx("splash")
	VoiceLines.say("rf_canoa", true)
	var hud = get_tree().current_scene.get_node_or_null("HUD")
	if hud and hud.has_method("mostrar_dica_canoa") and vezes == 1:
		hud.mostrar_dica_canoa()
	embarcou.emit()

func desembarcar(margem: int) -> void:
	if not embarcado:
		return
	embarcado = false
	if zeca:
		zeca.canoa = null
	piso_forma.set_deferred("disabled", true)
	_estacionar(margem)
	if margem == 1:
		_faisca_espera(1)
	desembarcou.emit("cais" if margem == 0 else "margem")

func _faisca_espera(margem: int) -> void:
	# o Faísca fica em terra (no cais, ou dá a volta pela margem e espera do outro lado)
	if is_instance_valid(faisca_espera):
		faisca_espera.queue_free()
	for f in get_tree().get_nodes_in_group("faisca_esperando"):
		f.queue_free()
	for f in get_tree().get_nodes_in_group("faisca_fugindo"):
		f.queue_free()
	var f := FaiscaEsperando.new()
	f.fixo = true
	f.texto = "O Faísca espera no cais!" if margem == 0 else "O Faísca veio pela margem!"
	f.iniciar(zeca)
	f.global_position = Vector2(faisca_cais_x if margem == 0 else faisca_margem_x, deck_y)
	if margem == 0:
		f.sprite.flip_h = false
	faisca_espera = f

func _remando(delta: float) -> void:
	var px: float = zeca.global_position.x
	# pisou na margem (cais ou margem oposta): desembarca e a canoa fica ali
	if zeca.is_on_floor() and (px < x0 - 10.0 or px > x1 + 10.0):
		desembarcar(0 if px < x0 else 1)
		return
	var alvo: float = clamp(px, x0 + LARG * 0.5 - 30.0, x1 - LARG * 0.5 + 30.0)
	global_position.x = move_toward(global_position.x, alvo, VEL_SEGUE * delta)
	global_position.y = _y_casco()
	# remo: balança quando o Zeca rema
	var v: float = zeca.velocity.x
	var lado_r: float = zeca.facing_direction
	remo.position = Vector2(zeca.global_position.x - global_position.x + 34.0 * lado_r, -70.0)
	if abs(v) > 30.0 and zeca.is_on_floor():
		remo.rotation = -lado_r * (0.5 + 0.45 * sin(t * 9.0))
	else:
		remo.rotation = lerp(remo.rotation, -lado_r * 0.35, 0.2)
	remo.visible = zeca.is_on_floor() or zeca.global_position.y > deck_y - 160.0

func _reposicionar() -> void:
	# voltou ao checkpoint: na água -> já embarcado ali; em terra -> canoa no cais mais perto
	if zeca == null:
		return
	var px: float = zeca.global_position.x
	if px > x0 and px < x1:
		if not embarcado:
			embarcado = true
			zeca.canoa = self
			piso_forma.set_deferred("disabled", false)
			remo.visible = true
			aviso.visible = false
		zeca.global_position.y = deck_y
		global_position = Vector2(clamp(px, x0 + LARG * 0.5 - 30.0, x1 - LARG * 0.5 + 30.0), _y_casco())
		if zeca.is_mounted:
			zeca.dismount_scared(0.0, false)
		if not is_instance_valid(faisca_espera):
			_faisca_espera(0)
	elif embarcado:
		desembarcar(0 if px < x0 else 1)
