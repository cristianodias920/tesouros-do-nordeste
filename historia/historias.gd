extends RefCounted
# Histórias (cutscenes) de cada fase/episódio. Para criar a de outra fase,
# acrescente uma entrada com a mesma estrutura e chame
# Historia.iniciar("<id>", "res://scenes/<Fase>.tscn").
#
# Cada cartão:
#   imagem  - ilustração 16:9 (cobre a tela)
#   quem    - "zeca" (balão de fala + voz) ou "faisca" (balão de onomatopeia + zurro)
#   texto   - texto do balão
#   audio   - voz (ogg) ou "" para só legenda; para o Faísca use "zurro"
#   balao   - centro do balão (0..1 da tela)
#   alvo    - para onde aponta o rabinho do balão (cabeça de quem fala, 0..1)
const HISTORIAS: Dictionary = {
	# Fase 1 (nova coleção) — Sigefredo Pacheco (Opção A para pinturas rupestres)
	"sigefredo": [
		{"imagem": "res://historia/sigefredo/card1.jpg", "quem": "zeca",
		 "texto": "Olha, Faísca, o Livro dos Tesouros abriu numa página nova! Vamos conhecer Sigefredo Pacheco, lá no Centro-Norte do Piauí.",
		 "audio": "res://audio/historia/sp_h1.ogg", "balao": Vector2(0.66, 0.17), "alvo": Vector2(0.21, 0.28)},
		{"imagem": "res://historia/sigefredo/card2.jpg", "quem": "zeca",
		 "texto": "A cidade tá em festa! É o festejo de Nossa Senhora da Conceição, e hoje tem cavalgada do Dia do Vaqueiro!",
		 "audio": "res://audio/historia/sp_h2.ogg", "balao": Vector2(0.55, 0.84), "alvo": Vector2(0.22, 0.30)},
		{"imagem": "res://historia/sigefredo/card3.jpg", "quem": "zeca",
		 "texto": "O Piauí guarda pinturas bem antigas nas pedras. E mais adiante tem uma cachoeira enorme, a Pedra Negra!",
		 "audio": "res://audio/historia/sp_h3.ogg", "balao": Vector2(0.76, 0.84), "alvo": Vector2(0.16, 0.30)},
		{"imagem": "res://historia/sigefredo/card4.jpg", "quem": "zeca",
		 "texto": "Serras, pedras pintadas e água caindo lá do alto. Bora juntar os tesouros, Faísca!",
		 "audio": "res://audio/historia/sp_h4.ogg", "balao": Vector2(0.72, 0.16), "alvo": Vector2(0.16, 0.28)},
	],
	# Fase 2 (nova coleção) — Luís Correia (PI). Narração: res://audio/historia/lc_h1..4.ogg
	"luis_correia": [
		{"imagem": "res://historia/luis_correia/card1.jpg", "quem": "zeca",
		 "texto": "Olha, Faísca, o Livro dos Tesouros abriu numa página nova! Vamos conhecer Luís Correia, no litoral do Piauí!",
		 "audio": "res://audio/historia/lc_h1.ogg", "balao": Vector2(0.66, 0.16), "alvo": Vector2(0.21, 0.20)},
		{"imagem": "res://historia/luis_correia/card2.jpg", "quem": "zeca",
		 "texto": "Antigamente esta cidade se chamava Amarração. Aqui fica a Igreja da padroeira, Nossa Senhora da Conceição!",
		 "audio": "res://audio/historia/lc_h2.ogg", "balao": Vector2(0.47, 0.15), "alvo": Vector2(0.18, 0.22)},
		{"imagem": "res://historia/luis_correia/card3.jpg", "quem": "zeca",
		 "texto": "Olha as pipas de kitesurf no céu! E aquela é a Árvore Penteada, um tamarindeiro moldado pelo vento do mar!",
		 "audio": "res://audio/historia/lc_h3.ogg", "balao": Vector2(0.60, 0.86), "alvo": Vector2(0.19, 0.22)},
		{"imagem": "res://historia/luis_correia/card4.jpg", "quem": "zeca",
		 "texto": "E no fim da viagem, o rio Igaraçu encontra o mar! Bora juntar os tesouros da praia, Faísca!",
		 "audio": "res://audio/historia/lc_h4.ogg", "balao": Vector2(0.66, 0.15), "alvo": Vector2(0.19, 0.22)},
	],
	"corrente": [
		{"imagem": "res://historia/corrente/card1.jpg", "quem": "zeca",
		 "texto": "Ei! Meu nome é Zeca, e eu moro aqui no Piauí.",
		 "audio": "res://audio/historia/h1.ogg", "balao": Vector2(0.64, 0.17), "alvo": Vector2(0.37, 0.25)},
		{"imagem": "res://historia/corrente/card2.jpg", "quem": "zeca",
		 "texto": "Muita gente acha que aqui só tem seca, chão rachado e desertificação... mas o Piauí é cheio de tesouros!",
		 "audio": "res://audio/historia/h2.ogg", "balao": Vector2(0.23, 0.56), "alvo": Vector2(0.41, 0.42)},
		{"imagem": "res://historia/corrente/card3.jpg", "quem": "zeca",
		 "texto": "Rios, praias, serras, festas, comidas, gente boa... eu vou juntar tudo isso pra mostrar pro mundo o quanto a nossa terra é rica!",
		 "audio": "res://audio/historia/h3.ogg", "balao": Vector2(0.66, 0.15), "alvo": Vector2(0.34, 0.3)},
		{"imagem": "res://historia/corrente/card4.jpg", "quem": "zeca",
		 "texto": "Hã? Quem tá aí?",
		 "audio": "res://audio/historia/h4.ogg", "balao": Vector2(0.3, 0.2), "alvo": Vector2(0.37, 0.4)},
		{"imagem": "res://historia/corrente/card5.jpg", "quem": "faisca",
		 "texto": "Ióóó-ióóó!",
		 "audio": "zurro", "balao": Vector2(0.22, 0.2), "alvo": Vector2(0.48, 0.42)},
		{"imagem": "res://historia/corrente/card6.jpg", "quem": "zeca",
		 "texto": "Faísca! Tu quer vir comigo, é?",
		 "audio": "res://audio/historia/h6.ogg", "balao": Vector2(0.27, 0.18), "alvo": Vector2(0.49, 0.38)},
		{"imagem": "res://historia/corrente/card7.jpg", "quem": "faisca",
		 "texto": "Ióóó!",
		 "audio": "zurro", "balao": Vector2(0.18, 0.17), "alvo": Vector2(0.45, 0.3)},
		{"imagem": "res://historia/corrente/card8.jpg", "quem": "zeca",
		 "texto": "Então bora! Primeira parada: Corrente!",
		 "audio": "res://audio/historia/h8.ogg", "balao": Vector2(0.6, 0.15), "alvo": Vector2(0.3, 0.3)},
	],
	# Fase 2 — Cristalândia (textos aprovados pelo Cristiano). Voz: res://audio/historia/cris_h1..4.ogg
	# (gravar com a Puck; enquanto o arquivo não existir, o cartão mostra só o balão).
	"cristalandia": [
		{"imagem": "res://historia/cristalandia/card1.jpg", "quem": "zeca",
		 "texto": "Corrente foi demais, Faísca! Agora é Cristalândia, bem aqui do lado.",
		 "audio": "res://audio/historia/cris_h1.ogg", "balao": Vector2(0.66, 0.2), "alvo": Vector2(0.3, 0.33)},
		{"imagem": "res://historia/cristalandia/card2.jpg", "quem": "zeca",
		 "texto": "Olha esse brilho! Não é à toa que o nome da cidade é Cristalândia.",
		 "audio": "res://audio/historia/cris_h2.ogg", "balao": Vector2(0.62, 0.15), "alvo": Vector2(0.3, 0.3)},
		{"imagem": "res://historia/cristalandia/card3.jpg", "quem": "zeca",
		 "texto": "É tempo dos festejos de Sant'Ana! Forró, festa, e a padroeira da cidade.",
		 "audio": "res://audio/historia/cris_h3.ogg", "balao": Vector2(0.7, 0.16), "alvo": Vector2(0.27, 0.36)},
		{"imagem": "res://historia/cristalandia/card4.jpg", "quem": "zeca",
		 "texto": "Bora juntar os tesouros dessa terra de cristais. Vamos embora, Faísca!",
		 "audio": "res://audio/historia/cris_h4.ogg", "balao": Vector2(0.42, 0.14), "alvo": Vector2(0.3, 0.4)},
	],
	# Fase 3 — Riacho Frio e Parnaguá (textos do plano; vozes rf_h1..4 gravadas).
	"riacho_frio": [
		{"imagem": "res://historia/riacho_frio/card1.jpg", "quem": "zeca",
		 "texto": "Cristalândia foi um brinco, Faísca! Agora a gente segue viagem: Riacho Frio fica logo ali na estrada.",
		 "audio": "res://audio/historia/rf_h1.ogg", "balao": Vector2(0.66, 0.18), "alvo": Vector2(0.27, 0.3)},
		{"imagem": "res://historia/riacho_frio/card2.jpg", "quem": "zeca",
		 "texto": "Olha esse riacho! Foi ele que deu o nome da cidade. Água boa, terra rica, gente da melhor.",
		 "audio": "res://audio/historia/rf_h2.ogg", "balao": Vector2(0.7, 0.16), "alvo": Vector2(0.4, 0.33)},
		{"imagem": "res://historia/riacho_frio/card3.jpg", "quem": "zeca",
		 "texto": "E ali na frente é Parnaguá, uma das cidades mais antigas do Piauí. Tem uma lagoa do tamanho do mundo!",
		 "audio": "res://audio/historia/rf_h3.ogg", "balao": Vector2(0.62, 0.15), "alvo": Vector2(0.24, 0.33)},
		{"imagem": "res://historia/riacho_frio/card4.jpg", "quem": "zeca",
		 "texto": "Duas terras, uma viagem só. Bora juntar os tesouros dessa água toda. Vamos embora, Faísca!",
		 "audio": "res://audio/historia/rf_h4.ogg", "balao": Vector2(0.64, 0.14), "alvo": Vector2(0.31, 0.36)},
	],
}
