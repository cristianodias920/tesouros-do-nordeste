extends Sprite2D
# Pessoa animada (Fase 3 ampliada): cada pessoa é um nó separado, com 4 quadros em loop
# (sprites/riacho_frio/amp/<nome>_0..3.png; os finais do ChatGPT entram com o mesmo nome).
# Pés na origem do nó. Opcional: anda devagar para lá e para cá (procissão).
@export var nome: String = "morador_a"
@export var fps: float = 4.0
@export var fase: float = 0.0              # desencontra pessoas do mesmo grupo
@export var altura: float = 190.0          # altura na tela (px do jogo)
@export var anda: float = 0.0              # distância da caminhada (0 = fica parado)
@export var vel_anda: float = 35.0
@export var olha_esquerda: bool = false
var quadros: Array[Texture2D] = []
var t: float = 0.0
var x0: float = 0.0
var dir: float = 1.0
var quadro: int = -1

func _ready() -> void:
	add_to_group("pessoas")
	centered = false
	for i in 4:
		quadros.append(load("res://sprites/riacho_frio/amp/%s_%d.png" % [nome, i]))
	var e: float = altura / quadros[0].get_height()
	scale = Vector2(e, e)
	x0 = position.x
	flip_h = olha_esquerda
	t = fase
	_por(0)

func _por(i: int) -> void:
	if i == quadro:
		return
	quadro = i
	texture = quadros[i]
	offset = Vector2(-texture.get_width() * 0.5, -(texture.get_height() - 4))

func largura() -> float:
	return quadros[0].get_width() * scale.x

func _process(delta: float) -> void:
	t += delta
	_por(int(t * fps) % 4)
	if anda > 0.0:
		position.x += dir * vel_anda * delta
		if position.x > x0 + anda:
			dir = -1.0
		elif position.x < x0:
			dir = 1.0
		flip_h = (dir < 0.0) != olha_esquerda
