extends RefCounted
# Trechos de ESTRADA entre cidades (padrão para fases com mais de uma cidade).
# Cada trecho: comprimento (px de estrada), área (nome na tela final), cidades das pontas
# e a lista de objetos, em ordem de distância:
#   {"t": "placa", "d": 1200, "lado": -1/1, "texto": "..."}      placa educativa na beira (só fatos confirmados)
#   {"t": "pedra"|"lama", "d": ..., "f": 0..2}                     desvia ou pula
#   {"t": "tronco", "d": ...}                                       tronco caído com raiz: a estrada toda (tem que pular)
#   {"t": "zebu", "d": ..., "f": 0..2, "de": -1/1}                 vaca zebu atravessando: desvia (vem do lado "de")
#   {"t": "gema", "d": ..., "f": 0..2, "alto": true/false}         tesouro (alto = só no pulo)
#   {"t": "bau", "d": ..., "f": 0..2}                              baú (1 tesouro)
#   {"t": "checkpoint", "d": ...}
const TRECHOS: Dictionary = {
	"riacho_frio_parnagua": {
		"comprimento": 30000.0,
		"area": "Estrada para Parnaguá",
		"de": "Riacho Frio", "para": "Parnaguá",
		"objetos": [
			{"t": "placa", "d": 1300, "lado": -1, "texto": "A PI-411 liga Corrente a Riacho Frio."},
			{"t": "gema", "d": 1700, "f": 1}, {"t": "gema", "d": 1850, "f": 1}, {"t": "gema", "d": 2000, "f": 1},
			{"t": "pedra", "d": 2900, "f": 1},
			{"t": "gema", "d": 2900, "f": 0},
			{"t": "lama", "d": 4200, "f": 2},
			{"t": "gema", "d": 5000, "f": 2}, {"t": "gema", "d": 5150, "f": 1}, {"t": "gema", "d": 5300, "f": 0},
			{"t": "tronco", "d": 6400},
			{"t": "gema", "d": 6400, "f": 1, "alto": true},
			{"t": "placa", "d": 7300, "lado": 1, "texto": "O Cerrado é o bioma de Riacho Frio."},
			{"t": "zebu", "d": 8600, "f": 0, "de": -1},
			{"t": "pedra", "d": 9800, "f": 0}, {"t": "pedra", "d": 9800, "f": 2},
			{"t": "gema", "d": 9800, "f": 1},
			{"t": "checkpoint", "d": 10800},
			{"t": "lama", "d": 12000, "f": 1},
			{"t": "gema", "d": 12000, "f": 2},
			{"t": "tronco", "d": 13400},
			{"t": "gema", "d": 13400, "f": 0, "alto": true},
			{"t": "placa", "d": 14500, "lado": -1, "texto": "Riacho Frio nasceu de Parnaguá: virou município em 1994."},
			{"t": "zebu", "d": 15900, "f": 2, "de": 1},
			{"t": "pedra", "d": 17200, "f": 1}, {"t": "lama", "d": 17200, "f": 0},
			{"t": "gema", "d": 17200, "f": 2},
			{"t": "bau", "d": 18500, "f": 0},
			{"t": "tronco", "d": 19600},
			{"t": "checkpoint", "d": 20600},
			{"t": "zebu", "d": 21900, "f": 1, "de": -1},
			{"t": "gema", "d": 21900, "f": 2},
			{"t": "pedra", "d": 23100, "f": 2},
			{"t": "gema", "d": 23000, "f": 0}, {"t": "gema", "d": 23200, "f": 0},
			{"t": "placa", "d": 24200, "lado": 1, "texto": "Rumo à Lagoa de Parnaguá!"},
			{"t": "lama", "d": 25300, "f": 0}, {"t": "pedra", "d": 25300, "f": 2},
			{"t": "tronco", "d": 26600},
			{"t": "gema", "d": 26600, "f": 2, "alto": true},
			{"t": "bau", "d": 27700, "f": 2},
			{"t": "gema", "d": 28600, "f": 1}, {"t": "gema", "d": 28750, "f": 1}, {"t": "gema", "d": 28900, "f": 1},
		],
	},
}
