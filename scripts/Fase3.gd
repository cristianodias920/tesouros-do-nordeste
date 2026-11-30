extends Node2D

# Fase 3 — Riacho Frio e Parnaguá: "Das águas frias à grande lagoa".
# Riacho Frio (plataforma, curto) -> PORTAL -> ESTRADA (vista de cima, scenes/Estrada.tscn)
# -> PORTAL -> Parnaguá (plataforma) até a Lagoa de Parnaguá, com a canoa (mecânica nova),
# as piranhas (inimigo novo) e o peixe da lagoa (comida nova). Música: reaproveita as faixas de Cristalândia.
const TXT_TUTORIAL_TOQUE := "Toque nas setas para andar e no botão da direita para pular. Monte no Faísca!"
const TXT_TUTORIAL_TECLADO := "Setas (ou A e D) para andar, Espaço ou W para pular. Monte no Faísca!"
# Valores iguais aos de tools/gerar_fase3.py (fase ampliada: plano_fase3_ampliada.md)
const RF_FIM := 16700.0
const PA_INI := 18000.0
const FIM_X := 38500.0
const PORTAL_IDA_X := 16560.0
const CHEGADA_PA := Vector2(18400, 780)
const LAGOA_X0 := 29700.0
const LAGOA_X1 := 35700.0
const LAGOA_MUS0 := 28700.0     # faixa mais aberta na lagoa (cris_cristais)
const FOLGA := 150.0
# Subsolo de Riacho Frio ("corte da terra"): o Zeca desce pelo poço do cata-vento e sai na beira do riacho
const POCO_X := 9880.0          # borda esquerda do poço
const SUB_X0 := 9680.0
const SUB_X1 := 13270.0         # começo da margem do riacho
const SUB_Y := 700.0            # abaixo disto (dentro de SUB_X0..SUB_X1) vale a linha de queda do subsolo
const E1_Y := 1260.0            # pisos: arenito, folhelho, aquífero
const E2_Y := 1640.0
const E3_Y := 2020.0
const SUB_QUEDA_Y := 2120.0
const SUB_AGUA_Y := 2082.0
const SUB_CAM_BAIXO := 2300
const CAM_BAIXO := 1000
const FAISCA_POCO_X := 9700.0
const FAISCA_SAIDA_X := 13440.0
const ALTO_Y := 480.0

var estrada: Estrada
var na_estrada: bool = false
var passou_estrada: bool = false
var musica_lagoa: bool = false
var falou_piranha: bool = false
var riachos: Array = [[14000.0, 14250.0], [15050.0, 15300.0]]
var lagoa_fundo: CanvasItem
var foi_ao_subsolo: bool = false
var saiu_do_subsolo: bool = false
var faisca_poco: Node2D = null

func _ready() -> void:
	GameManager.FASE_ID = "fase3_riacho_frio"
	AudioManager.usar_conjunto("cristalandia", "cris_festa")
	_textos_da_fase()
	if GameManager.celular:
		_textos_maiores()
	estrada = get_node("Estrada")
	estrada.terminou.connect(_sair_estrada)
	lagoa_fundo = get_node("ParallaxLagoa/Sprite2D")
	for g in get_node("Tesouros").get_children():
		if String(g.name).begins_with("PeixeLagoa"):
			g.body_entered.connect(func(b): if b is Player: VoiceLines.say("rf_peixe"))
		elif String(g.name).begins_with("Milho"):
			g.body_entered.connect(func(b): if b is Player: VoiceLines.say("rf_milho"))
	_limites(0, int(RF_FIM))

func _textos_da_fase() -> void:
	var t := "FASE 3 • RIACHO FRIO E PARNAGUÁ"
	var hud = get_node_or_null("HUD")
	if hud and hud.intro:
		var vb = hud.intro.get_child(1).get_child(0)
		vb.get_child(0).text = t
		var sub := Label.new()
		sub.name = "Subtitulo"
		sub.text = "Das águas frias à grande lagoa"
		sub.add_theme_font_size_override("font_size", 40)
		sub.add_theme_color_override("font_color", Color(0.85, 0.95, 1.0))
		sub.add_theme_color_override("font_outline_color", Color(0.18, 0.09, 0.02))
		sub.add_theme_constant_override("outline_size", 8)
		sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		vb.add_child(sub)
		vb.move_child(sub, 1)
		hud._center_intro()
	var titulo = get_node_or_null("HUD/TopCenter/PhaseTitleLabel")
	if titulo:
		titulo.text = t
	var dica: Label = get_node_or_null("Placas/DicaTutorial")
	if dica:
		dica.text = TXT_TUTORIAL_TOQUE if GameManager.celular else TXT_TUTORIAL_TECLADO

func _textos_maiores() -> void:
	for n in find_children("*", "Node2D", true, false):
		var sc = n.get_script()
		if sc == null:
			continue
		var caminho := String(sc.resource_path)
		if caminho.ends_with("PlacaInfo.gd"):
			n.scale *= 1.3
		elif caminho.ends_with("PlacaGrande.gd"):
			n.scale *= 1.15
	var lb: Label = get_node_or_null("Placas/DicaTutorial")
	if lb:
		lb.add_theme_font_size_override("font_size", 44)
		lb.offset_right = lb.offset_left + 1100
		lb.offset_bottom = lb.offset_top + 160

# ---------------- subsolo: linha de queda, água e câmera por zona (Player.gd pergunta à cena) ----------------
func no_subsolo(pos: Vector2) -> bool:
	return pos.x > SUB_X0 and pos.x < SUB_X1 and pos.y > SUB_Y

func queda_y(p: Node2D) -> float:
	return SUB_QUEDA_Y if no_subsolo(p.global_position) else Player.MAIN_QUEDA_Y

func agua_y(p: Node2D) -> float:
	return SUB_AGUA_Y if no_subsolo(p.global_position) else 812.0

func pode_planar(_p) -> bool:
	return false   # a Fase 3 não tem as nuvens de Corrente (o x delas cairia no subsolo)

func _subsolo(p: Player, pos: Vector2) -> void:
	var dentro: bool = no_subsolo(pos)
	var baixo: int = SUB_CAM_BAIXO if dentro else CAM_BAIXO
	if p.cam_limit_bottom != baixo and not na_estrada:
		p.cam_limit_bottom = baixo
		p.camera.limit_bottom = baixo
	# fundo de céu/chapada some debaixo da terra
	var cy: float = p.camera.get_screen_center_position().y
	var sub_a: float = clamp((cy - 820.0) / 300.0, 0.0, 1.0)
	get_node("ParallaxCeu").modulate.a = 1.0 - sub_a
	# o Faísca não cabe no poço: o Zeca desce e ele espera ao lado do cata-vento
	if p.is_mounted and pos.x > POCO_X - 150.0 and pos.x < POCO_X + 200.0 and pos.y < ALTO_Y + 120.0 and not p.viajando:
		p.dismount_scared(0.0, false)
		_faisca_parado(FAISCA_POCO_X, ALTO_Y, "O Faísca espera no poço!")
		VoiceLines.say("rf_poco", true)
	if dentro and pos.y > E1_Y - 200.0 and not foi_ao_subsolo:
		foi_ao_subsolo = true
		VoiceLines.say("rf_subsolo", true)
	# saiu pela fenda na beira do riacho: o Faísca deu a volta por cima e está ali
	if foi_ao_subsolo and not saiu_do_subsolo and pos.x > SUB_X1 + 20.0 and pos.y <= 800.0 and p.is_on_floor():
		saiu_do_subsolo = true
		var deixou: bool = is_instance_valid(faisca_poco) or not get_tree().get_nodes_in_group("faisca_esperando").is_empty() or not get_tree().get_nodes_in_group("faisca_fugindo").is_empty()
		if not p.is_mounted and deixou:   # (se nunca montou, o Faísca continua lá no começo)
			_faisca_parado(FAISCA_SAIDA_X, 780.0, "O Faísca deu a volta por cima!")
			faisca_poco.armado = true    # ele não acabou de descer: encostou, montou
		VoiceLines.say("rf_volta_superficie", true)

func _faisca_parado(x: float, y: float, txt: String) -> void:
	for g in ["faisca_esperando", "faisca_fugindo"]:
		for f in get_tree().get_nodes_in_group(g):
			f.queue_free()
	var f := FaiscaEsperando.new()
	f.fixo = true
	f.texto = txt
	f.iniciar(P())
	f.global_position = Vector2(x, y)
	f.sprite.flip_h = false
	faisca_poco = f

func P() -> Player:
	return get_tree().get_first_node_in_group("player") as Player

func _limites(esq: int, dir: int) -> void:
	var p := P()
	if p == null:
		return
	p.cam_limit_left = esq
	p.cam_limit_right = dir
	p._apply_camera_limits()

# ---------------- portal -> estrada -> portal ----------------
func entrar_estrada() -> void:
	var p := P()
	if na_estrada or passou_estrada or p == null:
		return
	na_estrada = true
	p.viajando = true
	AudioManager.play_sfx("powerup")
	var tw := create_tween()
	tw.tween_property(p.fade_rect, "color:a", 1.0, 0.35)
	tw.tween_callback(func():
		p.viajando = false
		p.na_estrada = true
		p.visible = false
		for g in ["faisca_esperando", "faisca_fugindo"]:
			for f in get_tree().get_nodes_in_group(g):
				f.queue_free()
		var hud = get_node_or_null("HUD")
		if hud:
			hud.layer = 2
			hud.esconder_toque = true
		p.fade_rect.color.a = 0.0
		estrada.iniciar()
		VoiceLines.say("rf_caminho_parnagua", true))

func _sair_estrada() -> void:
	var p := P()
	na_estrada = false
	passou_estrada = true
	p.na_estrada = false
	p.visible = true
	p.global_position = CHEGADA_PA
	p.velocity = Vector2.ZERO
	p.facing_direction = 1.0
	# o Faísca veio junto pela estrada
	var faisca = get_node_or_null("Faisca")
	if faisca:
		faisca.queue_free()
	if not p.is_mounted:
		p.is_mounted = true
		GameManager.is_mounted = true
		p.apply_character_scale()
	_limites(int(PA_INI), int(FIM_X))
	p.camera.offset.x = 0.0
	p.camera.reset_smoothing()
	p.invincibility_timer = 1.0
	var hud = get_node_or_null("HUD")
	if hud:
		hud.layer = 1
		hud.esconder_toque = false
		hud.touch_controls.visible = DisplayServer.is_touchscreen_available()
	GameManager.set_checkpoint(CHEGADA_PA + Vector2(0, -20))
	p.fade_rect.color.a = 1.0
	create_tween().tween_property(p.fade_rect, "color:a", 0.0, 0.45)

# ---------------- trechos (tela final) ----------------
func areas_da_fase() -> Array:
	return ["Chegada a Riacho Frio", "Centro de Riacho Frio", "São Benedito", "Chapada e cata-vento", "Por dentro da terra", "O Riacho Frio",
		"Estrada para Parnaguá", "Vila de Parnaguá", "Caminho do Mocambo", "Cais dos pescadores", "Lagoa de Parnaguá", "Margem da lagoa"]

func area_de(pos: Vector2) -> String:
	if pos.x < PA_INI:
		if no_subsolo(pos):
			return "Por dentro da terra"
		if pos.x < 2000:
			return "Chegada a Riacho Frio"
		if pos.x < 5200:
			return "Centro de Riacho Frio"
		if pos.x < 7600:
			return "São Benedito"
		if pos.x < SUB_X1:
			return "Chapada e cata-vento"
		return "O Riacho Frio"
	if pos.x < 23200:
		return "Vila de Parnaguá"
	if pos.x < 27200:
		return "Caminho do Mocambo"
	if pos.x < LAGOA_X0:
		return "Cais dos pescadores"
	if pos.x < LAGOA_X1:
		return "Lagoa de Parnaguá"
	return "Margem da lagoa"

func _process(_delta: float) -> void:
	var p := P()
	if p == null:
		return
	if na_estrada:
		AudioManager.tocar_musica("cris_festa")
		AudioManager.set_ambiente("passaros", 0.5)
		AudioManager.set_ambiente("rio", 0.0)
		return
	var pos: Vector2 = p.global_position
	_subsolo(p, pos)
	# portal da estrada (fim de Riacho Frio)
	if not passou_estrada and not p.viajando and abs(pos.x - PORTAL_IDA_X) < 60.0 and pos.y > 500.0 and not GameManager.is_level_ended:
		entrar_estrada()
	# música: faixa mais aberta (sinos) na lagoa, com folga na fronteira
	if musica_lagoa:
		if pos.x < LAGOA_MUS0 - FOLGA:
			musica_lagoa = false
	elif pos.x > LAGOA_MUS0:
		musica_lagoa = true
	if GameManager.is_level_ended:
		musica_lagoa = false
	AudioManager.tocar_musica("cris_cristais" if musica_lagoa else "cris_festa")
	# fundo da lagoa aparece aos poucos
	var cx: float = p.camera.get_screen_center_position().x
	var a: float = clamp((cx - (LAGOA_X0 - 1700.0)) / 900.0, 0.0, 1.0)
	lagoa_fundo.modulate.a = a
	get_node("ParallaxCerrado").modulate.a = 1.0 - a
	get_node("ParallaxChapada").modulate.a = 1.0 - a
	# ambiente: passarinhos no cerrado, água perto do riacho e da lagoa
	var dmin: float = 99999.0
	for r in riachos + [[LAGOA_X0, LAGOA_X1]]:
		var dd: float = 0.0 if (pos.x >= r[0] and pos.x <= r[1]) else min(abs(pos.x - r[0]), abs(pos.x - r[1]))
		dmin = min(dmin, dd)
	AudioManager.set_ambiente("passaros", 0.35 if musica_lagoa else 0.6)
	AudioManager.set_ambiente("rio", clamp(1.0 - dmin / 900.0, 0.0, 1.0))
	# primeira piranha pulando perto do Zeca: ele avisa
	if not falou_piranha and p.canoa != null:
		for pr in get_tree().get_nodes_in_group("enemies"):
			if pr is InimigoPiranha and pr.estado >= 1 and abs(pr.base_x - pos.x) < 900.0:
				falou_piranha = true
				VoiceLines.say("rf_piranha", true)
				break
