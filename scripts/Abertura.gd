extends Control
# Abertura da Editora Horizonte Social (antes do "Toque para começar" e do menu).
# Tela toda branca, a logo no centro: aparece (0,8 s), fica (2 s) e some para o branco (0,8 s);
# depois o jogo segue com uma transição suave. Toque, clique ou tecla pula.
# A logo vem de tools/preparar_logo.py (sprites/editora/logo_horizonte.png, fundo #FFFFFF);
# sem o arquivo, mostra só o texto.
const PROXIMA := "res://scenes/Splash.tscn"
const LOGO := "res://sprites/editora/logo_horizonte.png"
const COR_ARQ := "res://sprites/editora/cor_texto.txt"
const TEXTO := "Um jogo da"
const T_ENTRA := 0.8
const T_FICA := 2.0
const T_SAI := 0.8
var conteudo: Control
var saindo: bool = false
var tw: Tween

static func pular_nos_testes() -> bool:
	# os testes automáticos (autoload Diag) vão direto, a menos que peçam a abertura
	return Engine.get_main_loop().root.has_node("Diag") and not ("abertura=1" in OS.get_cmdline_user_args())

func _ready() -> void:
	RenderingServer.set_default_clear_color(Color.WHITE)
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var fundo := ColorRect.new()
	fundo.color = Color.WHITE
	fundo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fundo)
	if pular_nos_testes():
		_ir.call_deferred()
		return
	var vp: Vector2 = get_viewport_rect().size
	var cel: bool = GameManager.celular
	var cor := Color("#1B2A4A")
	if FileAccess.file_exists(COR_ARQ):
		var c := FileAccess.get_file_as_string(COR_ARQ).strip_edges()
		if c.begins_with("#"): cor = Color(c)
	conteudo = VBoxContainer.new()
	conteudo.name = "Conteudo"
	(conteudo as VBoxContainer).alignment = BoxContainer.ALIGNMENT_CENTER
	conteudo.add_theme_constant_override("separation", 18)
	conteudo.set_anchors_preset(Control.PRESET_FULL_RECT)
	conteudo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(conteudo)
	var txt := Label.new()
	txt.name = "Texto"
	txt.text = TEXTO
	txt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	txt.add_theme_font_size_override("font_size", 50 if cel else 42)
	txt.add_theme_color_override("font_color", cor)
	conteudo.add_child(txt)
	if ResourceLoader.exists(LOGO):
		var logo := TextureRect.new()
		logo.name = "Logo"
		logo.texture = load(LOGO)
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		var lado: float = min(vp.y * (0.62 if cel else 0.56), vp.x * 0.5)
		logo.custom_minimum_size = Vector2(vp.x, lado)
		logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
		conteudo.add_child(logo)
	else:
		txt.text = "Um jogo da Editora Horizonte Social"
	conteudo.modulate.a = 0.0
	tw = create_tween()
	tw.tween_property(conteudo, "modulate:a", 1.0, T_ENTRA).set_trans(Tween.TRANS_SINE)
	tw.tween_interval(T_FICA)
	tw.tween_property(conteudo, "modulate:a", 0.0, T_SAI).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(_ir)

func _input(event: InputEvent) -> void:
	if saindo or conteudo == null:
		return
	var pula: bool = (event is InputEventKey and event.pressed and not event.echo) \
		or (event is InputEventMouseButton and event.pressed) or (event is InputEventScreenTouch and event.pressed)
	if pula:
		get_viewport().set_input_as_handled()
		if tw: tw.kill()
		saindo = true
		var t2 := create_tween()
		t2.tween_property(conteudo, "modulate:a", 0.0, 0.25)
		t2.tween_callback(_ir)

func _ir() -> void:
	saindo = true
	# véu branco que sobrevive à troca de cena e some devagar: o título aparece do branco, sem piscar
	var veu := CanvasLayer.new()
	veu.layer = 120
	veu.name = "VeuAbertura"
	var r := ColorRect.new()
	r.color = Color.WHITE
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veu.add_child(r)
	get_tree().root.add_child(veu)
	get_tree().change_scene_to_file(PROXIMA)
	# volta a cor de fundo do jogo (a abertura usa branco)
	RenderingServer.set_default_clear_color(ProjectSettings.get_setting("rendering/environment/defaults/default_clear_color"))
	var t := veu.create_tween()
	t.tween_interval(0.1)
	t.tween_property(r, "color:a", 0.0, 0.6).set_trans(Tween.TRANS_SINE)
	t.tween_callback(veu.queue_free)
