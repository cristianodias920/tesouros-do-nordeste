extends Node2D
# Fase 2 — Luís Correia (PI): "Praias, dunas e o encontro do rio com o mar"
# Coleção Editora Horizonte Social.
const FIM_X: int = 17500
const CAM_BAIXO: int = 1040
const CHAO_Y: float = 780.0

const TXT_TUTORIAL_TECLADO := "Ande com ← → (ou A D)  •  Pule com ESPAÇO (ou ↑)\nSuba no Faísca e explore as praias de Luís Correia!"
const TXT_TUTORIAL_TOQUE := "Use ◀ ▶ para andar  •  PULAR para saltar\nSuba no Faísca e explore as praias de Luís Correia!"

var musica_calma: bool = false
var faisca_final_posto: bool = false

@onready var parallax_praia: Parallax2D = $ParallaxPraia
@onready var parallax_lagoa: Parallax2D = $ParallaxLagoa
@onready var parallax_porto: Parallax2D = $ParallaxPorto

func _ready() -> void:
	GameManager.FASE_ID = "fase2_luis_correia"
	_limites(0, FIM_X)
	AudioManager.usar_conjunto("cristalandia", "cris_festa")
	_ajustar_hud()
	if GameManager.celular:
		_textos_maiores()
	AudioManager.set_ambiente("passaros", 0.35)
	AudioManager.set_ambiente("rio", 0.45)
	var p := P()
	if p:
		p.cam_limit_bottom = CAM_BAIXO
		p.camera.limit_bottom = CAM_BAIXO

func _ajustar_hud() -> void:
	var t := "FASE 2 • LUÍS CORREIA, PIAUÍ"
	var hud = get_node_or_null("HUD")
	if hud and hud.intro:
		var vb = hud.intro.get_child(1).get_child(0)
		vb.get_child(0).text = t
		var sub := Label.new()
		sub.name = "Subtitulo"
		sub.text = "Praias, dunas e o encontro do rio com o mar"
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

func pode_planar(_p) -> bool:
	return false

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
		"Chegada pelo coqueiral",
		"Cidade, Igreja Matriz e CRAS",
		"Lagoa do Sobradinho",
		"Dunas móveis e mirante do vento",
		"Praia do Coqueiro",
		"Árvore Penteada",
		"Manguezal e tartarugas",
		"Porto Amarração",
	]

func area_de(pos: Vector2) -> String:
	var a := areas_da_fase()
	var limites := [2600, 5400, 7600, 9600, 12000, 13800, 15800]
	for i in limites.size():
		if pos.x < limites[i]:
			return a[i]
	return a[7]

# Final: se o Zeca chega a pé ao molhe, o Faísca está esperando lá, olhando o pôr do sol.
func _final(p: Player, pos: Vector2) -> void:
	if faisca_final_posto or pos.x < 16600.0 or p.is_mounted:
		return
	if not get_tree().get_nodes_in_group("faisca_esperando").is_empty():
		return
	faisca_final_posto = true
	var f := FaiscaEsperando.new()
	f.fixo = true
	f.texto = "O Faísca espera no molhe!"
	f.iniciar(p)
	f.global_position = Vector2(16960, CHAO_Y)
	f.sprite.flip_h = true

func _process(_delta: float) -> void:
	var p := P()
	if p == null:
		return
	var pos: Vector2 = p.global_position
	_final(p, pos)
	var cx: float = p.camera.get_screen_center_position().x
	# praia -> lagoa e dunas (5400..9600) -> praia -> porto ao pôr do sol
	var a_lagoa_in: float = clamp((cx - 5000.0) / 900.0, 0.0, 1.0)
	var a_lagoa_out: float = clamp((cx - 9300.0) / 900.0, 0.0, 1.0)
	var a_lagoa: float = a_lagoa_in * (1.0 - a_lagoa_out)
	var a_porto: float = clamp((cx - 15400.0) / 900.0, 0.0, 1.0)
	if parallax_praia:
		parallax_praia.modulate.a = (1.0 - a_lagoa) * (1.0 - a_porto)
	if parallax_lagoa:
		parallax_lagoa.modulate.a = a_lagoa
	if parallax_porto:
		parallax_porto.modulate.a = a_porto

	if musica_calma:
		if pos.x < 5200.0 or pos.x > 16000.0:
			musica_calma = false
	elif pos.x > 5600.0 and pos.x < 15600.0:
		musica_calma = true
	if GameManager.is_level_ended:
		musica_calma = false
	AudioManager.tocar_musica("cris_cristais" if musica_calma else "cris_festa")
	AudioManager.set_ambiente("passaros", 0.3)
	AudioManager.set_ambiente("rio", 0.5 if a_porto < 0.5 else 0.7)
