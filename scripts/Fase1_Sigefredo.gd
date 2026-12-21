extends Node2D
# Fase 1 — Sigefredo Pacheco (PI): "Serras, pinturas e a Cachoeira da Pedra Negra"
# Coleção Editora Horizonte Social.
const FIM_X: int = 17000
const CAM_BAIXO: int = 1040
const POCO_CAM_BAIXO: int = 1240
const POCO_X0: float = 14050.0
const POCO_X1: float = 16050.0
const POCO_QUEDA_Y: float = 1260.0
const POCO_AGUA_Y: float = 1035.0
const ESCADA_TOPO_X: float = 14220.0
const TOPO_Y: float = 630.0
const FAISCA_TOPO_X: float = 14120.0
const FAISCA_SAIDA_X: float = 16120.0

const TXT_TUTORIAL_TECLADO := "Ande com ← → (ou A D)  •  Pule com ESPAÇO (ou ↑)\nSuba no Faísca e explore Sigefredo Pacheco!"
const TXT_TUTORIAL_TOQUE := "Use ◀ ▶ para andar  •  PULAR para saltar\nSuba no Faísca e explore Sigefredo Pacheco!"

var musica_serra: bool = false
var foi_ao_poco: bool = false
var saiu_do_poco: bool = false
var faisca_topo: FaiscaEsperando = null

@onready var parallax_cidade: Parallax2D = $ParallaxCidade
@onready var parallax_serra: Parallax2D = $ParallaxSerra
@onready var cachoeira_fundo: Sprite2D = $CachoeiraFundo

func _ready() -> void:
	GameManager.FASE_ID = "fase1_sigefredo"
	_limites(0, FIM_X)
	AudioManager.usar_conjunto("cristalandia", "cris_festa")
	_ajustar_hud()
	if GameManager.celular:
		_textos_maiores()
	AudioManager.set_ambiente("passaros", 0.55)
	AudioManager.set_ambiente("rio", 0.0)
	var p := P()
	if p:
		p.cam_limit_bottom = CAM_BAIXO
		p.camera.limit_bottom = CAM_BAIXO

func _ajustar_hud() -> void:
	var t := "FASE 1 • SIGEFREDO PACHECO, PIAUÍ"
	var hud = get_node_or_null("HUD")
	if hud and hud.intro:
		var vb = hud.intro.get_child(1).get_child(0)
		vb.get_child(0).text = t
		var sub := Label.new()
		sub.name = "Subtitulo"
		sub.text = "Serras, pinturas e a Cachoeira da Pedra Negra"
		sub.add_theme_font_size_override("font_size", 38)
		sub.add_theme_color_override("font_color", Color(0.88, 0.96, 1.0))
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
		lb.add_theme_font_size_override("font_size", 40)
		lb.offset_right = lb.offset_left + 1100
		lb.offset_bottom = lb.offset_top + 150

# ---- Cachoeira da Pedra Negra: zona do poço ----
func no_poco(pos: Vector2) -> bool:
	return pos.x > POCO_X0 and pos.x < POCO_X1

func queda_y(p: Node2D) -> float:
	return POCO_QUEDA_Y if no_poco(p.global_position) else Player.MAIN_QUEDA_Y

func agua_y(p: Node2D) -> float:
	return POCO_AGUA_Y if no_poco(p.global_position) else 812.0

func pode_planar(_p) -> bool:
	return false

func _poco(p: Player, pos: Vector2) -> void:
	var dentro: bool = no_poco(pos)
	var baixo: int = POCO_CAM_BAIXO if dentro else CAM_BAIXO
	if p.cam_limit_bottom != baixo:
		p.cam_limit_bottom = baixo
		p.camera.limit_bottom = baixo
	# Faísca espera no alto da escada enquanto o Zeca desce a pé até o poço
	if p.is_mounted and pos.x > ESCADA_TOPO_X - 110.0 and pos.x < ESCADA_TOPO_X + 160.0 and pos.y < TOPO_Y + 80.0:
		p.dismount_scared(0.0, false)
		_faisca_parado(FAISCA_TOPO_X, TOPO_Y, "O Faísca espera no alto!")
		VoiceLines.say("sp_faisca_topo", true)
	if dentro and pos.y > 860.0 and not foi_ao_poco:
		foi_ao_poco = true
		VoiceLines.say("sp_poco", true)
	# Saiu do poço pela margem direita: o Faísca deu a volta por cima
	if foi_ao_poco and not saiu_do_poco and pos.x > 15880.0 and pos.y <= TOPO_Y + 30.0 and p.is_on_floor():
		saiu_do_poco = true
		var deixou: bool = is_instance_valid(faisca_topo) or not get_tree().get_nodes_in_group("faisca_esperando").is_empty() or not get_tree().get_nodes_in_group("faisca_fugindo").is_empty()
		if not p.is_mounted and deixou:
			_faisca_parado(FAISCA_SAIDA_X, TOPO_Y, "O Faísca deu a volta por cima!")
			faisca_topo.armado = true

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
	if txt.begins_with("O Faísca espera"):
		# aviso à direita do Faísca, sobre a cachoeira, sem cobrir a placa do Guia
		f.aviso.position.x = 250.0 * f.k
	faisca_topo = f

func P() -> Player:
	return get_tree().get_first_node_in_group("player") as Player

func _limites(esq: int, dir: int) -> void:
	var p := P()
	if p == null:
		return
	p.cam_limit_left = esq
	p.cam_limit_right = dir
	p._apply_camera_limits()

func areas_da_fase() -> Array:
	return [
		"Chegada",
		"Cidade em festa",
		"Saída para a serra",
		"Trilha da serra",
		"Abrigo das pinturas",
		"Descida ao Bem Bom",
		"Cachoeira da Pedra Negra",
		"Chegada final",
	]

func area_de(pos: Vector2) -> String:
	if pos.x < 1800:
		return "Chegada"
	if pos.x < 6500:
		return "Cidade em festa"
	if pos.x < 8500:
		return "Saída para a serra"
	if pos.x < 10900:
		return "Trilha da serra"
	if pos.x < 12800:
		return "Abrigo das pinturas"
	if pos.x < 14000:
		return "Descida ao Bem Bom"
	if pos.x < 16200:
		return "Cachoeira da Pedra Negra"
	return "Chegada final"

func _process(_delta: float) -> void:
	var p := P()
	if p == null:
		return
	var pos: Vector2 = p.global_position
	_poco(p, pos)

	# Transição suave de fundos conforme a câmera avança
	var cx: float = p.camera.get_screen_center_position().x
	var a_serra: float = clamp((cx - 6400.0) / 1100.0, 0.0, 1.0)
	var a_cach: float = clamp((cx - 13400.0) / 900.0, 0.0, 1.0)
	if parallax_cidade:
		parallax_cidade.modulate.a = 1.0 - a_serra
	if parallax_serra:
		parallax_serra.modulate.a = a_serra * (1.0 - a_cach)
	if cachoeira_fundo:
		cachoeira_fundo.modulate.a = a_cach

	# Música: festiva na cidade, contemplativa na serra/abrigo/cachoeira
	if musica_serra:
		if pos.x < 6500.0:
			musica_serra = false
	elif pos.x > 7100.0:
		musica_serra = true
	if GameManager.is_level_ended:
		musica_serra = false
	AudioManager.tocar_musica("cris_cristais" if musica_serra else "cris_festa")

	# Ambiente: passarinhos no cerrado e água perto do riacho das Furnas e da Cachoeira da Pedra Negra
	var d_riacho: float = 0.0 if (pos.x >= 7600.0 and pos.x <= 9400.0) else min(abs(pos.x - 7600.0), abs(pos.x - 9400.0))
	var d_cach: float = 0.0 if (pos.x >= 14000.0 and pos.x <= 16200.0) else min(abs(pos.x - 14000.0), abs(pos.x - 16200.0))
	var dmin: float = min(d_riacho, d_cach)
	AudioManager.set_ambiente("passaros", 0.35 if a_cach > 0.5 else 0.58)
	AudioManager.set_ambiente("rio", clamp(1.0 - dmin / 950.0, 0.0, 1.0))
