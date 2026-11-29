extends CanvasLayer
class_name Estrada
# TRECHO DE ESTRADA (padrão para fases com mais de uma cidade).
# Vista de cima/de trás: a estrada rola e o Zeca no Faísca sobe a tela, em 3 faixas.
#   A/D ou setas: troca de faixa   •   Espaço ou W: pula (o Faísca pula)
#   seta para cima: acelera um pouco   •   seta para baixo ou S: freia e dá ré (para voltar num tesouro)
# Obstáculos: pedra e poça de lama (desvia ou pula), tronco caído com raiz (a estrada toda: pula),
# vaca zebu atravessando (desvia). Sempre aparece um aviso ("PULA!" / "DESVIA!") antes.
# Batida: perde 1 coração e fica piscando um pouco. Checkpoints na estrada (o FIM DA AVENTURA
# continua do último). Os tesouros entram no total da fase desde o começo (grupo "gemas").
# Configuração por trecho em EstradaTrechos.gd; a fase chama iniciar() e escuta "terminou".
signal comecou
signal terminou
signal aviso_mostrado(texto: String, tipo: String)
signal bateu(tipo: String)

const Trechos = preload("res://scripts/EstradaTrechos.gd")
@export var trecho: String = "riacho_frio_parnagua"

const VEL_BASE: float = 500.0
const VEL_MAX: float = 700.0     # segurando para cima
const VEL_RE: float = -320.0     # ré (segurando para baixo)
const ACEL: float = 520.0
const FREIO: float = 1100.0
const PULO_DUR: float = 0.72
const PULO_MARGEM: float = 0.07  # começo/fim do pulo ainda encosta no chão
const FAIXA_DX: float = 233.0    # distância entre faixas (px de estrada)
const ESC_CHAO: float = 1.6
const CHAO_CENTRO_X: float = 1092.5   # centro da estrada na textura larga
const RIDER_Y: float = 0.72      # altura do Zeca na tela (fração)
const AVISO_T: float = 1.9       # aviso antes de chegar (s)
const INVUL: float = 1.6
# meia-largura (na estrada) da zona de batida e da largura de cada tipo
const ZONA: Dictionary = {"pedra": 70.0, "lama": 85.0, "tronco": 70.0, "zebu": 95.0}
const PULAVEL: Dictionary = {"pedra": true, "lama": true, "tronco": true, "zebu": false}

var cfg: Dictionary = {}
var comprimento: float = 30000.0
var ativo: bool = false
var acabou: bool = false
var d: float = 0.0
var vel: float = 0.0
var faixa: int = 1
var x_rider: float = 0.0       # em px de estrada (0 = centro)
var pulo_t: float = -1.0
var invul: float = 0.0
var ckp_d: float = 0.0
var anim_t: float = 0.0
var batidas: int = 0
var avisos: Array = []          # histórico (testes): [d, texto, tipo]
var k: float = 1.0
var vp: Vector2 = Vector2(1920, 1080)
var forcar_toque: bool = false

var mundo: Node2D
var chao: Array = []
var rider: Sprite2D
var sombra: Polygon2D
var quadros: Array = []
var objs: Array = []            # {t, d, f, x, node, avisado, ...}
var tesouros: Array = []
var placas: Array = []
var aviso_lbl: Label
var aviso_t: float = 0.0
var faixa_marca: Polygon2D
var banner: PanelContainer
var banner_lbl: Label
var banner_t: float = 0.0
var fila_banner: Array = []
var dica: PanelContainer
var dica_t: float = 0.0
var progresso_barra: Control
var progresso_marca: TextureRect
var fade: ColorRect
var toque: Node2D
var botoes: Dictionary = {}
var portal_fim: Sprite2D
var portal_ini: Sprite2D

func _ready() -> void:
	layer = 1
	visible = false
	cfg = Trechos.TRECHOS.get(trecho, {})
	comprimento = float(cfg.get("comprimento", 30000.0))
	_montar()
	get_viewport().size_changed.connect(_layout)
	GameManager.continuou_do_checkpoint.connect(_continuar)

# ---------------- montagem ----------------
func _tex(p: String) -> Texture2D:
	return load(p) as Texture2D

func _montar() -> void:
	mundo = Node2D.new()
	mundo.name = "Mundo"
	add_child(mundo)
	var tc: Texture2D = _tex("res://sprites/riacho_frio/estrada_chao_larga.png")
	for i in 3:
		var s := Sprite2D.new()
		s.texture = tc
		s.centered = false
		s.z_index = -10
		mundo.add_child(s)
		chao.append(s)
	for i in 5:
		quadros.append(_tex("res://sprites/riacho_frio/estrada_zeca_%d.png" % i))
	portal_ini = _sprite("res://sprites/corrente/portal.png", 2)
	portal_fim = _sprite("res://sprites/corrente/portal.png", 2)
	var area: String = String(cfg.get("area", "Estrada"))
	for o in cfg.get("objetos", []):
		var ob: Dictionary = o.duplicate()
		ob["d"] = float(ob.d)
		ob["avisado"] = false
		ob["f"] = int(ob.get("f", 1))
		ob["x"] = _x_faixa(ob.f)
		match String(ob.t):
			"pedra":
				ob["node"] = _sprite("res://sprites/riacho_frio/estrada_pedra.png", 2, 190.0)
			"lama":
				ob["node"] = _sprite("res://sprites/riacho_frio/estrada_lama.png", 1, 210.0)
			"tronco":
				var s := _sprite("res://sprites/riacho_frio/estrada_galho_raiz.png", 1)
				var e: float = 437.0 / 557.0 * ESC_CHAO
				s.scale = Vector2(e, e)
				s.set_meta("esc", e)
				# centro da estrada dentro da imagem do tronco (x 713 de 1536)
				s.offset = Vector2(-(713.0 - 768.0), 0)
				ob["node"] = s
				ob["x"] = 0.0
			"zebu":
				var s := _sprite("res://sprites/riacho_frio/estrada_zebu.png", 3, 120.0)
				ob["node"] = s
				ob["x_alvo"] = _x_faixa(ob.f)
				ob["x0"] = float(ob.get("de", -1)) * 620.0
				ob["x"] = ob.x0
				ob["andando"] = false
				ob["andou"] = 0.0
			"gema", "bau":
				var tz := EstradaTesouro.new()
				tz.d = ob.d; tz.faixa = ob.f; tz.alto = bool(ob.get("alto", false)); tz.bau = ob.t == "bau"
				tz.area_fixa = area
				tz.name = ("Bau" if tz.bau else "Gema") + str(tesouros.size() + 1)
				mundo.add_child(tz)
				var s := Sprite2D.new()
				if tz.bau:
					s.texture = _tex("res://sprites/riacho_frio/estrada_bau.png")
					var e: float = 130.0 / s.texture.get_width()
					s.scale = Vector2(e, e)
				else:
					s.texture = _tex("res://sprites/items/gema.png")
					var e: float = 74.0 / max(s.texture.get_width(), s.texture.get_height())
					s.scale = Vector2(e, e)
				tz.add_child(s)
				tz.z_index = 4 if tz.alto else 3
				ob["node"] = tz
				tesouros.append(tz)
			"placa":
				var s := _sprite("res://sprites/riacho_frio/estrada_placa.png", 2, 170.0)
				ob["node"] = s
				ob["x"] = float(ob.get("lado", -1)) * 470.0
				ob["mostrou"] = false
				placas.append(ob)
			"checkpoint":
				var s := _sprite("res://sprites/items/bandeira_piaui.png", 2, 110.0)
				ob["node"] = s
				ob["x"] = 400.0
				ob["ativado"] = false
		objs.append(ob)
	# sombra e Zeca no Faísca
	sombra = Polygon2D.new()
	var pts := PackedVector2Array()
	for i in 24:
		var a: float = TAU * i / 24.0
		pts.append(Vector2(cos(a) * 62.0, sin(a) * 26.0))
	sombra.polygon = pts
	sombra.color = Color(0.15, 0.08, 0.03, 0.35)
	sombra.z_index = 4
	mundo.add_child(sombra)
	rider = Sprite2D.new()
	rider.name = "ZecaFaisca"
	rider.texture = quadros[0]
	rider.z_index = 6
	mundo.add_child(rider)
	faixa_marca = Polygon2D.new()
	faixa_marca.polygon = PackedVector2Array([Vector2(-90, -40), Vector2(90, -40), Vector2(0, 40)])
	faixa_marca.color = Color(1, 0.3, 0.15, 0.8)
	faixa_marca.z_index = 7
	faixa_marca.visible = false
	mundo.add_child(faixa_marca)
	_montar_ui()
	_layout()

func _sprite(p: String, z: int, largura: float = 0.0) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = _tex(p)
	s.z_index = z
	if largura > 0.0:
		var e: float = largura / s.texture.get_width()
		s.scale = Vector2(e, e)
		s.set_meta("esc", e)
	else:
		s.set_meta("esc", 1.0)
	mundo.add_child(s)
	return s

func _rotulo(txt: String, tam: int, cor: Color, contorno: int = 10) -> Label:
	var l := Label.new()
	l.text = txt
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_outline_color", Color(0.22, 0.1, 0.03))
	l.add_theme_constant_override("outline_size", contorno)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

func _painel(cor: Color) -> PanelContainer:
	var pc := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = cor
	sb.border_color = Color(0.45, 0.27, 0.1)
	sb.set_border_width_all(5)
	sb.set_corner_radius_all(20)
	sb.content_margin_left = 28; sb.content_margin_right = 28
	sb.content_margin_top = 12; sb.content_margin_bottom = 14
	pc.add_theme_stylebox_override("panel", sb)
	pc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return pc

func _montar_ui() -> void:
	var cel: bool = GameManager.celular
	aviso_lbl = _rotulo("", 110 if cel else 96, Color(1, 0.93, 0.35), 16)
	aviso_lbl.name = "Aviso"
	aviso_lbl.visible = false
	aviso_lbl.z_index = 50   # UI sempre por cima dos objetos da estrada (portal, árvores...)
	add_child(aviso_lbl)
	banner = _painel(Color(0.98, 0.93, 0.8, 0.95))
	banner.name = "PlacaEstrada"
	banner_lbl = _rotulo("", 40 if cel else 34, Color(0.3, 0.15, 0.04), 0)
	banner_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	banner.add_child(banner_lbl)
	banner.visible = false
	banner.z_index = 50   # UI sempre por cima dos objetos da estrada (portal, árvores...)
	add_child(banner)
	dica = _painel(Color(0.27, 0.15, 0.06, 0.72))
	dica.name = "DicaEstrada"
	# linhas já quebradas no texto (sem autowrap: com autowrap o painel ficava com a altura errada,
	# um cartão escuro enorme cobrindo a estrada e o texto fora da tela)
	var dl := _rotulo("", 28 if cel else 28, Color(1, 0.96, 0.84), 6)
	if cel:
		dl.text = "Botões: ◀ ▶ trocam de faixa • PULO: o Faísca pula\n▲ acelera • ▼ freia e dá ré (volte para pegar um tesouro!)"
	else:
		dl.text = "A/D ou setas: trocar de faixa • Espaço ou W: pular\nSeta para cima: acelera • Seta para baixo ou S: freia e dá ré"
	dica.add_child(dl)
	dica.visible = false
	dica.z_index = 50   # UI sempre por cima dos objetos da estrada (portal, árvores...)
	add_child(dica)
	# barra de progresso: cidade de saída -> cidade de chegada
	progresso_barra = Control.new()
	progresso_barra.name = "Progresso"
	progresso_barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fundo := ColorRect.new()
	fundo.name = "Fundo"
	fundo.color = Color(0.25, 0.13, 0.05, 0.75)
	fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	progresso_barra.add_child(fundo)
	var l1 := _rotulo(String(cfg.get("de", "")), 26, Color(1, 0.96, 0.84), 6)
	l1.name = "De"
	progresso_barra.add_child(l1)
	var l2 := _rotulo(String(cfg.get("para", "")), 26, Color(1, 0.96, 0.84), 6)
	l2.name = "Para"
	progresso_barra.add_child(l2)
	progresso_marca = TextureRect.new()
	progresso_marca.texture = quadros[0]
	progresso_marca.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	progresso_marca.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	progresso_marca.size = Vector2(30, 70)
	progresso_marca.mouse_filter = Control.MOUSE_FILTER_IGNORE
	progresso_barra.add_child(progresso_marca)
	add_child(progresso_barra)
	# botões de toque (esquerda, direita, pulo, acelera, freia)
	toque = Node2D.new()
	toque.name = "Toque"
	add_child(toque)
	for par in [["esq", "move_left", "res://sprites/ui/btn_left.png", 0.0], ["dir", "move_right", "res://sprites/ui/btn_right.png", 0.0],
			["pulo", "estrada_pula", "res://sprites/ui/btn_jump.png", 0.0], ["acel", "estrada_acelera", "res://sprites/ui/btn_right.png", -PI / 2],
			["freio", "descer", "res://sprites/ui/btn_right.png", PI / 2]]:
		var holder := Node2D.new()
		holder.name = "Btn_" + par[0]
		var b := TouchScreenButton.new()
		b.texture_normal = _tex(par[2])
		b.action = par[1]
		b.passby_press = true
		var w: float = b.texture_normal.get_width()
		var e: float = 150.0 / w
		b.scale = Vector2(e, e)
		holder.add_child(b)
		if par[3] != 0.0:
			# gira em volta do centro do botão
			b.position = Vector2(-75, -75)
			var piv := Node2D.new()
			holder.remove_child(b)
			piv.add_child(b)
			piv.rotation = par[3]
			piv.position = Vector2(75, 75)
			holder.add_child(piv)
		# nome embaixo do botão (o pulo e o acelera têm seta parecida)
		var nomes_btn := {"esq": "", "dir": "", "pulo": "PULA", "acel": "ACELERA", "freio": "FREIA / RÉ"}
		if String(nomes_btn[par[0]]) != "":
			var lb := _rotulo(String(nomes_btn[par[0]]), 26, Color(1, 0.96, 0.84), 7)
			lb.name = "Nome"
			lb.size = Vector2(200, 34)
			lb.position = Vector2(-25, 150)
			lb.mouse_filter = Control.MOUSE_FILTER_IGNORE
			holder.add_child(lb)
		toque.add_child(holder)
		botoes[par[0]] = holder
	toque.visible = false
	fade = ColorRect.new()
	fade.color = Color(1.0, 0.95, 0.82, 0.0)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.z_index = 60   # UI sempre por cima dos objetos da estrada (portal, árvores...)
	add_child(fade)

func _layout() -> void:
	vp = get_viewport().get_visible_rect().size
	k = vp.y / 1080.0
	var cel: bool = GameManager.celular
	aviso_lbl.size = Vector2(900, 160)
	aviso_lbl.position = Vector2(vp.x * 0.5 - 450, vp.y * 0.30 - 80)
	var bw: float = min(1000.0 if cel else 860.0, vp.x - 200.0)
	banner_lbl.custom_minimum_size = Vector2(bw - 56, 0)
	banner.reset_size()
	_posicionar_dica()
	var pw: float = 560.0
	progresso_barra.position = Vector2(vp.x * 0.5 - pw * 0.5, 120.0 * (1.5 if cel else 1.0))
	progresso_barra.size = Vector2(pw, 40)
	var fu: ColorRect = progresso_barra.get_node("Fundo")
	fu.position = Vector2(0, 16); fu.size = Vector2(pw, 10)
	var l1: Label = progresso_barra.get_node("De")
	l1.size = Vector2(200, 36); l1.position = Vector2(-210, 3)
	var l2: Label = progresso_barra.get_node("Para")
	l2.size = Vector2(200, 36); l2.position = Vector2(pw + 10, 3)
	fade.position = Vector2.ZERO
	fade.size = vp
	var btn: float = 150.0
	var mb: float = 40.0
	var y: float = vp.y - btn - mb
	botoes.esq.position = Vector2(mb, y)
	botoes.dir.position = Vector2(mb + btn + 30, y)
	botoes.pulo.position = Vector2(vp.x - btn - mb, y)
	botoes.freio.position = Vector2(vp.x - btn * 2 - mb - 40, y)
	botoes.acel.position = Vector2(vp.x - btn * 2 - mb - 40, y - btn - 50)

# Dica dos controles: painel pequeno embaixo, entre os botões de toque, sem cobrir o Faísca nem o HUD
func _posicionar_dica() -> void:
	dica.size = Vector2.ZERO
	dica.reset_size()
	dica.position = Vector2((vp.x - dica.size.x) * 0.5, vp.y - dica.size.y - 30.0)

func _x_faixa(f: int) -> float:
	return (float(f) - 1.0) * FAIXA_DX

# ---------------- ciclo ----------------
func iniciar(d0: float = 0.0) -> void:
	visible = true
	ativo = true
	acabou = false
	d = d0
	ckp_d = d0
	vel = 0.0
	faixa = 1
	x_rider = 0.0
	pulo_t = -1.0
	# tecla que já vinha apertada (andando para o portal) não troca de faixa sozinha
	_ant_esq = true; _ant_dir = true; _ant_pul = true
	invul = 0.0
	add_to_group("voz_alvo")
	_layout()
	toque.visible = forcar_toque or GameManager.celular or DisplayServer.is_touchscreen_available()
	dica.visible = true
	dica_t = 7.0
	fade.color.a = 1.0
	create_tween().tween_property(fade, "color:a", 0.0, 0.45)
	comecou.emit()

func ponto_cabeca() -> Vector2:
	# para o balão de fala do Zeca
	return rider.position + Vector2(0, -170.0 * k)

func no_ar() -> bool:
	return pulo_t >= PULO_MARGEM and pulo_t <= PULO_DUR - PULO_MARGEM

func pular() -> void:
	if pulo_t < 0.0:
		pulo_t = 0.0
		AudioManager.play_sfx("jump")

var _ant_esq := false
var _ant_dir := false
var _ant_pul := false

func trocar_faixa(dir: int) -> void:
	faixa = clamp(faixa + dir, 0, 2)

func _input(event: InputEvent) -> void:
	if not ativo:
		return
	if event is InputEventKey and event.pressed:
		toque.visible = forcar_toque
	elif event is InputEventScreenTouch:
		toque.visible = true

func _process(delta: float) -> void:
	if not ativo:
		return
	if GameManager.is_level_ended:
		_desenhar()
		return
	# controles
	# (borda de subida feita aqui mesmo: vale para teclado, toque e teste, em qualquer quadro)
	var esq: bool = Input.is_action_pressed("move_left")
	var dir: bool = Input.is_action_pressed("move_right")
	var pul: bool = Input.is_action_pressed("estrada_pula")
	if esq and not _ant_esq:
		trocar_faixa(-1)
	if dir and not _ant_dir:
		trocar_faixa(1)
	if pul and not _ant_pul:
		pular()
	_ant_esq = esq; _ant_dir = dir; _ant_pul = pul
	var acel: bool = Input.is_action_pressed("estrada_acelera")
	var freia: bool = Input.is_action_pressed("descer")
	var alvo: float = VEL_BASE
	if acel:
		alvo = VEL_MAX
	if freia:
		alvo = VEL_RE
	var taxa: float = FREIO if (alvo < vel and vel > 0.0) or (freia) else ACEL
	if not acabou:
		vel = move_toward(vel, alvo, taxa * delta)
		d = max(d + vel * delta, 0.0)
		if d <= 0.0 and vel < 0.0:
			vel = 0.0
	x_rider = move_toward(x_rider, _x_faixa(faixa), 1800.0 * delta)
	if pulo_t >= 0.0:
		pulo_t += delta
		if pulo_t > PULO_DUR:
			pulo_t = -1.0
	if invul > 0.0:
		invul -= delta
	anim_t += delta * clamp(abs(vel) / 500.0, 0.0, 1.6)
	_objetos(delta)
	_ui(delta)
	_desenhar()
	if not acabou and d >= comprimento - 30.0:
		_chegar()

func _objetos(delta: float) -> void:
	var marca_ok: bool = false
	for o in objs:
		var t: String = o.t
		var ad: float = o.d - d            # distância à frente
		match t:
			"zebu":
				if not o.andando and ad < 1500.0 and ad > -200.0:
					o.andando = true
				if o.andando and o.andou < 1.0:
					o.andou = min(o.andou + delta / 1.7, 1.0)
					var tt: float = o.andou
					o.x = lerp(float(o.x0), float(o.x_alvo), tt * tt * (3.0 - 2.0 * tt))
			"checkpoint":
				if not o.ativado and d >= o.d:
					o.ativado = true
					ckp_d = o.d
					AudioManager.play_sfx("checkpoint")
					_mostrar_aviso("CHECKPOINT!", "checkpoint", 1.0)
			"placa":
				if not o.mostrou and ad < 350.0:
					o.mostrou = true
					fila_banner.append(String(o.texto))
			"gema", "bau":
				var tz: EstradaTesouro = o.node
				if not tz.collected and abs(ad) < 60.0 and abs(x_rider - o.x) < 120.0 and (not tz.alto or no_ar()):
					tz.pegar()
					_pegou(tz)
		if PULAVEL.has(t):
			# aviso antes de chegar (indo para a frente)
			var v_ef: float = max(vel, 300.0)
			if not o.avisado and vel > 40.0 and ad > 0.0 and ad / v_ef < AVISO_T:
				o.avisado = true
				_avisar(o)
			if ad < -300.0 or ad > 2600.0:
				o.avisado = false   # já passou (ou deu ré para longe): avisa de novo quando chegar outra vez
			# de ré também avisa (obstáculo atrás)
			if not o.get("avisado_re", false) and vel < -40.0 and ad < 0.0 and -ad / max(-vel, 200.0) < 1.3:
				o["avisado_re"] = true
				_avisar(o)
			if ad > 300.0:
				o["avisado_re"] = false
			if o.avisado and ad > 0.0 and ad < 1300.0 and t != "tronco":
				marca_ok = true
				faixa_marca.position = Vector2(vp.x * 0.5 + float(o.x) * k, _y_tela(o.d) - 120.0 * k)
			# batida
			var faixa_ok: bool = t == "tronco" or abs(x_rider - float(o.x)) < 140.0
			if invul <= 0.0 and abs(ad) < ZONA[t] and faixa_ok and not (PULAVEL[t] and no_ar()):
				_bater(t)
	faixa_marca.visible = marca_ok and fmod(anim_t * 4.0, 1.0) < 0.75

func _avisar(o: Dictionary) -> void:
	var t: String = o.t
	var txt: String = "PULA!" if t == "tronco" else "DESVIA!"
	# vários obstáculos lado a lado: um aviso só
	_mostrar_aviso(txt, t, 1.3)
	avisos.append([o.d, txt, t])
	aviso_mostrado.emit(txt, t)

func _mostrar_aviso(txt: String, tipo: String, dur: float) -> void:
	aviso_lbl.text = txt
	aviso_lbl.visible = true
	aviso_t = dur
	aviso_lbl.add_theme_color_override("font_color", Color(0.6, 1, 0.6) if tipo == "checkpoint" else Color(1, 0.93, 0.35))
	aviso_lbl.pivot_offset = aviso_lbl.size * 0.5
	aviso_lbl.scale = Vector2.ONE * 1.4
	create_tween().tween_property(aviso_lbl, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK)

func _bater(t: String) -> void:
	batidas += 1
	invul = INVUL
	vel = min(vel, 200.0)
	bateu.emit(t)
	AudioManager.play_sfx("zurro")
	GameManager.take_damage()
	var tw := create_tween()
	tw.tween_property(rider, "rotation", 0.18, 0.06)
	tw.tween_property(rider, "rotation", -0.18, 0.08)
	tw.tween_property(rider, "rotation", 0.0, 0.06)

func _pegou(tz: EstradaTesouro) -> void:
	var s: Node2D = tz
	var tw := create_tween()
	tw.tween_property(s, "scale", Vector2.ONE * 1.6, 0.15)
	tw.parallel().tween_property(s, "modulate:a", 0.0, 0.2)

func _ui(delta: float) -> void:
	if aviso_t > 0.0:
		aviso_t -= delta
		aviso_lbl.visible = aviso_t > 0.0
	# o aviso (PULA!/DESVIA!) nunca fica embaixo da placa da estrada: desce para baixo dela
	var aviso_y: float = vp.y * 0.30 - 80
	if banner.visible:
		aviso_y = max(aviso_y, banner.position.y + banner.size.y - 10.0)
	aviso_lbl.position.y = aviso_y
	if dica_t > 0.0:
		dica_t -= delta
		dica.modulate.a = clamp(dica_t, 0.0, 1.0)
		dica.visible = dica_t > 0.0
		if dica.visible:
			_posicionar_dica()
	if banner_t > 0.0:
		banner_t -= delta
		banner.modulate.a = clamp(banner_t * 2.0, 0.0, 1.0)
		if banner_t <= 0.0:
			banner.visible = false
	elif fila_banner.size() > 0:
		_mostrar_banner(String(fila_banner.pop_front()))
	var fr: float = clamp(d / comprimento, 0.0, 1.0)
	progresso_marca.position = Vector2(fr * progresso_barra.size.x - 15.0, -14)

func _mostrar_banner(txt: String) -> void:
	banner_lbl.text = txt
	banner.visible = true
	banner.modulate.a = 1.0
	banner.reset_size()
	var cel: bool = GameManager.celular
	banner.position = Vector2((vp.x - banner.size.x) * 0.5, 180.0 * (1.5 if cel else 1.0))
	banner_t = 5.0

func _y_tela(od: float) -> float:
	return vp.y * RIDER_Y - (od - d) * k

func _desenhar() -> void:
	var cx: float = vp.x * 0.5
	var ry: float = vp.y * RIDER_Y
	# chão: ladrilhos verticais
	var e: float = ESC_CHAO * k
	var P: float = 1236.0 * ESC_CHAO     # período em px de estrada
	var j0: int = int(floor((d - ry / k) / P)) - 1
	for i in chao.size():
		var j: int = j0 + i
		var s: Sprite2D = chao[i]
		s.scale = Vector2(e, e)
		var y_base: float = ry - (j * P - d) * k
		s.position = Vector2(cx - CHAO_CENTRO_X * e, y_base - P * k)
	for o in objs:
		var n: Node2D = o.node
		var y: float = _y_tela(o.d)
		var vis: bool = y > -500.0 * k and y < vp.y + 500.0 * k
		n.visible = vis
		if not vis:
			continue
		var esc: float = float(n.get_meta("esc", 1.0)) if n.has_meta("esc") else 1.0
		match String(o.t):
			"gema", "bau":
				var tz: EstradaTesouro = n
				if tz.collected and tz.modulate.a <= 0.01:
					n.visible = false
				var bob: float = sin(anim_t * 5.0 + o.d) * 6.0
				var alt: float = -90.0 if tz.alto else 0.0
				n.position = Vector2(cx + float(o.x) * k, y + (alt + bob) * k)
				if not tz.collected:
					n.scale = Vector2.ONE * k * (1.15 if tz.alto else 1.0)
			"zebu":
				n.scale = Vector2(esc, esc) * k
				n.position = Vector2(cx + float(o.x) * k, y)
				var andando: bool = o.andando and o.andou < 1.0
				n.rotation = (PI / 2.0 * -float(o.get("de", -1))) * (1.0 if andando else 0.35) + sin(anim_t * 9.0) * (0.05 if andando else 0.015)
			_:
				n.scale = Vector2(esc, esc) * k
				n.position = Vector2(cx + float(o.x) * k, y)
	portal_ini.visible = d < 1400.0
	portal_ini.scale = Vector2.ONE * 0.55 * k
	portal_ini.position = Vector2(cx, _y_tela(-60.0) + 40.0 * k)
	portal_fim.scale = Vector2.ONE * 0.75 * k
	portal_fim.position = Vector2(cx, _y_tela(comprimento) - 120.0 * k)
	portal_fim.visible = comprimento - d < 2500.0
	portal_fim.modulate = Color(1, 1, 1).lerp(Color(1.2, 1.15, 0.95), 0.5 + 0.5 * sin(anim_t * 3.0))
	# Zeca no Faísca
	var h: float = 0.0
	var tex: Texture2D
	if pulo_t >= 0.0:
		var u: float = pulo_t / PULO_DUR
		h = sin(u * PI)
		tex = quadros[4]
	else:
		tex = quadros[int(fposmod(anim_t * 10.0, 4.0))] if abs(vel) > 20.0 else quadros[0]
	rider.texture = tex
	var re: float = 0.46 * k * (1.0 + 0.2 * h)
	rider.scale = Vector2(re, re)
	rider.position = Vector2(cx + x_rider * k, ry - 60.0 * k * h - 90.0 * k)
	rider.modulate.a = 0.45 if (invul > 0.0 and fmod(invul * 10.0, 1.0) < 0.5) else 1.0
	sombra.position = Vector2(cx + x_rider * k, ry + 60.0 * k)
	sombra.scale = Vector2.ONE * k * (1.0 - 0.35 * h)

func _chegar() -> void:
	acabou = true
	vel = 0.0
	AudioManager.play_sfx("powerup")
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 0.4)
	tw.tween_callback(func():
		ativo = false
		visible = false
		remove_from_group("voz_alvo")
		fade.color.a = 0.0
		terminou.emit())

func _continuar() -> void:
	# FIM DA AVENTURA na estrada: volta ao último checkpoint da estrada (tesouros pegos continuam pegos)
	if not ativo:
		return
	d = ckp_d
	vel = 0.0
	invul = 2.0
	pulo_t = -1.0
	for o in objs:
		if o.t == "zebu" and o.d > d:
			o.andando = false; o.andou = 0.0; o.x = o.x0
		if PULAVEL.has(o.t) and o.d > d:
			o.avisado = false

# ---------------- testes ----------------
func tesouros_restantes() -> int:
	var n := 0
	for tz in tesouros:
		if not tz.collected:
			n += 1
	return n
