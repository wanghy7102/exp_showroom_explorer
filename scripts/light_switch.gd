extends StaticBody3D

@export var room_name: String = "Room"
@export var target_lights: Array[NodePath] = []
@export var emissive_fixtures: Array[NodePath] = []
@export var starts_on: bool = true

@onready var rocker: MeshInstance3D = get_node_or_null("Rocker")

var is_on: bool = true
var _fixture_mats: Array[StandardMaterial3D] = []
var _base_emissions: Array[float] = []

func _ready() -> void:
	add_to_group("light_switches")
	is_on = starts_on
	for path in emissive_fixtures:
		var node := get_node_or_null(path)
		if node is MeshInstance3D:
			var mat: Material = node.get_active_material(0)
			if mat is StandardMaterial3D:
				var dup := mat.duplicate() as StandardMaterial3D
				node.set_surface_override_material(0, dup)
				_fixture_mats.append(dup)
				_base_emissions.append(max(dup.emission_energy_multiplier, 1.4))
	_apply_state()

func get_prompt() -> String:
	var state_str := "Off" if is_on else "On"
	return "[E] Turn %s %s Lights" % [state_str, room_name]

func interact() -> void:
	set_lights_on(not is_on)

func set_lights_on(state: bool) -> void:
	is_on = state
	_apply_state()

func _apply_state() -> void:
	for path in target_lights:
		var node := get_node_or_null(path)
		if node is Light3D:
			node.visible = is_on
	for i in range(_fixture_mats.size()):
		var mat := _fixture_mats[i]
		mat.emission_enabled = is_on
		mat.emission_energy_multiplier = _base_emissions[i] if is_on else 0.0
	if rocker != null:
		rocker.rotation.x = deg_to_rad(-12.0 if is_on else 12.0)
