extends RefCounted
# Lista das fases do jogo — Editora Horizonte Social (As 8 Cidades Clientes).
# Uma fase "pronta" tem cena; senão o jogo mostra a tela "Em breve".
# Uma fase fica liberada quando a anterior foi concluída (Progresso).
const LISTA: Array = [
	{"id": "fase1_sigefredo", "num": 1, "nome": "Sigefredo Pacheco",
	 "cena": "res://scenes/Fase1_SigefredoPacheco.tscn", "historia": "sigefredo",
	 "frase": "Serras, pinturas e a Cachoeira da Pedra Negra",
	 "imagem": "res://sprites/sigefredo/sig_cachoeira_pedra_negra.png"},
	{"id": "fase2_luis_correia", "num": 2, "nome": "Luís Correia",
	 "cena": "res://scenes/Fase2_LuisCorreia.tscn", "historia": "luis_correia",
	 "frase": "Praias, dunas e o encontro do rio com o mar",
	 "imagem": "res://sprites/luis_correia/lc_fundo_praia.png"},
	{"id": "fase3_santo_antonio_lisboa", "num": 3, "nome": "Santo Antônio de Lisboa",
	 "cena": "", "historia": "",
	 "frase": "A terra do caju no coração do Piauí",
	 "imagem": "res://sprites/sigefredo/sig_fundo_serra.png"},
	{"id": "fase4_joaquim_pires", "num": 4, "nome": "Joaquim Pires",
	 "cena": "", "historia": "",
	 "frase": "Lagoas, veredas e histórias do Norte do Piauí",
	 "imagem": "res://sprites/sigefredo/sig_fundo_cidade.png"},
	{"id": "fase5_cajueiro_praia", "num": 5, "nome": "Cajueiro da Praia",
	 "cena": "", "historia": "",
	 "frase": "O berço do peixe-boi-marinho no litoral piauiense",
	 "imagem": "res://sprites/sigefredo/sig_fundo_serra.png"},
	{"id": "fase6_batalha", "num": 6, "nome": "Batalha",
	 "cena": "", "historia": "",
	 "frase": "Tradição, cultura e o Vale do Longá",
	 "imagem": "res://sprites/sigefredo/sig_fundo_cidade.png"},
	{"id": "fase7_paes_landim", "num": 7, "nome": "Paes Landim",
	 "cena": "", "historia": "",
	 "frase": "Sertão de fé, trabalho e alegria no sul do Piauí",
	 "imagem": "res://sprites/sigefredo/sig_fundo_serra.png"},
	{"id": "fase8_tobias_barreto", "num": 8, "nome": "Tobias Barreto (SE)",
	 "cena": "", "historia": "",
	 "frase": "A terra dos bordados e da cultura sergipana",
	 "imagem": "res://sprites/sigefredo/sig_fundo_cidade.png"},
]

static func info(id: String) -> Dictionary:
	for f in LISTA:
		if f.id == id:
			return f
	return {}

static func indice(id: String) -> int:
	for i in LISTA.size():
		if LISTA[i].id == id:
			return i
	return -1

static func proxima(id: String) -> Dictionary:
	var i := indice(id)
	if i < 0 or i + 1 >= LISTA.size():
		return {}
	return LISTA[i + 1]

static func pronta(id: String) -> bool:
	var f := info(id)
	return not f.is_empty() and String(f.cena) != "" and ResourceLoader.exists(String(f.cena))

static func desbloqueada(id: String) -> bool:
	var i := indice(id)
	if i <= 0:
		return i == 0
	return bool(Progresso.fase(LISTA[i - 1].id).concluida)

# Começa a fase (historinha -> fase) ou mostra a tela "Em breve"
static func jogar(tree: SceneTree, id: String) -> void:
	tree.paused = false
	AudioManager.set_ambiente("passaros", 0.0)
	AudioManager.set_ambiente("rio", 0.0)
	GameManager.reset_game()
	if not pronta(id):
		EmBreve.fase_id = id
		tree.change_scene_to_file("res://scenes/EmBreve.tscn")
		return
	Progresso.set_opcao("fase_menu", id)
	var f := info(id)
	AudioManager.start_music()
	Historia.iniciar(tree, String(f.historia), String(f.cena))
