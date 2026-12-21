extends Control

@onready var btn_start: Button = $VBoxContainer/BtnStart
@onready var btn_sound: Button = $VBoxContainer/BtnSound
const Estrela = preload("res://scripts/HUD.gd").Estrela
const Fases = preload("res://scripts/Fases.gd")

func _ready() -> void:
	btn_start.pressed.connect(_on_start_pressed)
	btn_sound.pressed.connect(_on_sound_pressed)
	update_sound_button()
	btn_start.custom_minimum_size.x = 540
	btn_start.grab_focus()
	_mostrar_progresso()
	AudioManager.start_music()

# ---- Escolha de fase: grade 2x4 com as 8 cidades da Editora Horizonte Social ----
var fase_escolhida: String = "fase1_sigefredo"
var cartoes: Dictionary = {}   # id -> Button
var aviso: Label
var caixa_fases: GridContainer

func _mostrar_progresso() -> void:
	var padrao: String = String(Fases.LISTA[0].id)
	var salvo = Progresso.get_opcao("fase_menu", padrao)
	fase_escolhida = String(salvo) if typeof(salvo) == TYPE_STRING else padrao
	if Fases.indice(fase_escolhida) < 0 or not Fases.desbloqueada(fase_escolhida):
		fase_escolhida = padrao

	# Subtítulo discreto acima dos cartões
	var sub_ed := _rot("Editora Horizonte Social  •  Coleção de Cidades", 24, Color(1.0, 0.94, 0.72))
	sub_ed.name = "SubtituloColecao"
	sub_ed.anchor_left = 0.5; sub_ed.anchor_right = 0.5
	sub_ed.anchor_top = 0.5; sub_ed.anchor_bottom = 0.5
	sub_ed.offset_left = -600; sub_ed.offset_right = 600
	sub_ed.offset_top = -228; sub_ed.offset_bottom = -196
	add_child(sub_ed)

	caixa_fases = GridContainer.new()
	caixa_fases.name = "Fases"
	caixa_fases.columns = 4
	caixa_fases.add_theme_constant_override("h_separation", 20)
	caixa_fases.add_theme_constant_override("v_separation", 18)
	caixa_fases.anchor_left = 0.5; caixa_fases.anchor_right = 0.5
	caixa_fases.anchor_top = 0.5; caixa_fases.anchor_bottom = 0.5
	caixa_fases.offset_left = -850; caixa_fases.offset_right = 850
	caixa_fases.offset_top = -194; caixa_fases.offset_bottom = 136
	caixa_fases.grow_horizontal = Control.GROW_DIRECTION_BOTH
	add_child(caixa_fases)
	for f in Fases.LISTA:
		var b := _cartao_fase(f)
		caixa_fases.add_child(b)
		cartoes[f.id] = b

	aviso = Label.new()
	aviso.name = "AvisoFase"
	aviso.add_theme_font_size_override("font_size", 28)
	aviso.add_theme_color_override("font_color", Color(1, 0.95, 0.75))
	aviso.add_theme_color_override("font_outline_color", Color(0.2, 0.08, 0.02))
	aviso.add_theme_constant_override("outline_size", 8)
	aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	aviso.anchor_left = 0.5; aviso.anchor_right = 0.5
	aviso.anchor_top = 0.5; aviso.anchor_bottom = 0.5
	aviso.offset_left = -780; aviso.offset_right = 780
	aviso.offset_top = 148; aviso.offset_bottom = 192
	aviso.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(aviso)

	# Reposiciona a coluna de botões abaixo da grade
	$VBoxContainer.offset_top = 204.0
	$VBoxContainer.offset_bottom = 404.0
	_escolher(fase_escolhida, false)

func _estilo_cartao(cor: Color, borda: Color, larg: int) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = cor
	sb.border_color = borda
	sb.set_border_width_all(larg)
	sb.set_corner_radius_all(18)
	sb.shadow_size = 5
	sb.shadow_offset = Vector2(0, 4)
	return sb

func _cartao_fase(f: Dictionary) -> Button:
	var id: String = f.id
	var livre: bool = Fases.desbloqueada(id)
	var pronta: bool = Fases.pronta(id)
	var b := Button.new()
	b.name = "Fase_" + id
	b.custom_minimum_size = Vector2(408, 152)
	b.focus_mode = Control.FOCUS_ALL
	b.clip_contents = true
	var vb := VBoxContainer.new()
	vb.set_anchors_preset(Control.PRESET_FULL_RECT)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 3)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(vb)

	var l0 := _rot("FASE %d" % int(f.num), 20, Color(0.98, 0.84, 0.45))
	vb.add_child(l0)

	var nome_txt: String = String(f.nome)
	var tam_nome: int = 24 if nome_txt.length() > 18 else (28 if nome_txt.length() > 14 else 32)
	var l1 := _rot(nome_txt, tam_nome, Color(1, 0.97, 0.86))
	if nome_txt.length() > 18:
		l1.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l1.custom_minimum_size = Vector2(380, 0)
	vb.add_child(l1)

	var info := Progresso.fase(id)
	if not pronta:
		vb.add_child(_rot("EM BREVE", 22, Color(1.0, 0.82, 0.38)))
	elif not livre:
		vb.add_child(_rot("BLOQUEADA", 22, Color(0.95, 0.75, 0.6)))
		var ant: Dictionary = Fases.LISTA[max(Fases.indice(id) - 1, 0)]
		vb.add_child(_rot("Vença %s" % ant.nome, 17, Color(0.95, 0.9, 0.8)))
	else:
		var hb := HBoxContainer.new()
		hb.alignment = BoxContainer.ALIGNMENT_CENTER
		hb.add_theme_constant_override("separation", 6)
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		for i in 3:
			var e = Estrela.new()
			e.cheia = i < int(info.estrelas)
			e.custom_minimum_size = Vector2(32, 32)
			e.mouse_filter = Control.MOUSE_FILTER_IGNORE
			hb.add_child(e)
		vb.add_child(hb)
		if info.concluida:
			vb.add_child(_rot("Tesouros %d/%d  •  %s" % [info.melhor_tesouros, int(info.total), Progresso.formatar_tempo(info.melhor_tempo)], 18, Color(0.92, 0.97, 0.86)))
		else:
			vb.add_child(_rot("JOGAR AGORA!" if Fases.indice(id) == 0 else "Nova!", 19, Color(0.86, 1.0, 0.76)))

	b.set_meta("livre", livre and pronta)
	b.set_meta("pronta", pronta)
	b.pressed.connect(_on_cartao.bind(id))
	return b

func _rot(txt: String, tam: int, cor: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0.18, 0.08, 0.02))
	l.add_theme_constant_override("outline_size", 6)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _on_cartao(id: String) -> void:
	var f := Fases.info(id)
	if not Fases.pronta(id):
		aviso.text = "%s — Em breve! (%s)" % [String(f.nome), String(f.get("frase", ""))]
		var b: Button = cartoes[id]
		var x0: float = b.position.x
		var t := create_tween()
		for i in 2:
			t.tween_property(b, "position:x", x0 + 8, 0.04)
			t.tween_property(b, "position:x", x0 - 8, 0.04)
		t.tween_property(b, "position:x", x0, 0.04)
		return
	if not Fases.desbloqueada(id):
		var ant: Dictionary = Fases.LISTA[max(Fases.indice(id) - 1, 0)]
		aviso.text = "Vença %s para liberar %s!" % [ant.nome, f.nome]
		return
	if id == fase_escolhida:
		_on_start_pressed()
		return
	_escolher(id, true)

func _escolher(id: String, salvar: bool) -> void:
	fase_escolhida = id
	var f := Fases.info(id)
	for k in cartoes:
		var b: Button = cartoes[k]
		var livre: bool = b.get_meta("livre")
		var sel: bool = k == id
		var cor := Color(0.24, 0.14, 0.06, 0.92) if livre else Color(0.20, 0.15, 0.11, 0.80)
		if sel:
			cor = Color(0.35, 0.21, 0.07, 0.96)
		var borda := Color(1.0, 0.86, 0.35) if sel else (Color(0.94, 0.82, 0.46, 0.85) if livre else Color(0.60, 0.52, 0.42, 0.65))
		var sbn := _estilo_cartao(cor, borda, 7 if sel else 3)
		for st in ["normal", "hover", "pressed", "focus"]:
			b.add_theme_stylebox_override(st, sbn if st != "focus" else _estilo_foco())
		b.modulate = Color(1, 1, 1) if livre else Color(0.86, 0.84, 0.80)
		b.scale = Vector2.ONE
	var lbl: Label = get_node_or_null("TitleBox/Fase")
	if lbl:
		lbl.text = "Fase %d: %s" % [int(f.num), f.nome]
		lbl.modulate.a = 0.0
	btn_start.text = "JOGAR: " + String(f.nome).to_upper() if Fases.pronta(id) else "VER " + String(f.nome).to_upper()
	aviso.text = String(f.get("frase", ""))
	if salvar:
		Progresso.set_opcao("fase_menu", id)

func _estilo_foco() -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.draw_center = false
	sb.border_color = Color(1, 1, 0.85)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(18)
	sb.expand_margin_left = 4; sb.expand_margin_right = 4
	sb.expand_margin_top = 4; sb.expand_margin_bottom = 4
	return sb

func _on_start_pressed() -> void:
	AudioManager.start_music()
	GameManager.reset_game()
	Fases.jogar(get_tree(), fase_escolhida)

func _on_sound_pressed() -> void:
	AudioManager.toggle_sound()
	update_sound_button()

func update_sound_button() -> void:
	if btn_sound:
		btn_sound.text = "SOM: LIGADO" if AudioManager.sound_enabled else "SOM: MUDO"
