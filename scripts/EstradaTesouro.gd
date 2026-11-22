extends Node2D
class_name EstradaTesouro
# Tesouro da estrada (vista de cima). Fica no grupo "gemas" desde o começo da fase,
# para entrar no total do HUD; area_fixa diz em que trecho ele está (tela final).
var collected: bool = false
var area_fixa: String = "Estrada"
var d: float = 0.0          # posição na estrada (px)
var faixa: int = 1
var alto: bool = false      # só pega no pulo
var bau: bool = false

func _ready() -> void:
	add_to_group("gemas")

func pegar() -> void:
	if collected:
		return
	collected = true
	remove_from_group("gemas")
	GameManager.add_gem()
