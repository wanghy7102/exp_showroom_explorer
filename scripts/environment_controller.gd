extends Node

signal time_of_day_changed(label: String)

@export var world_environment_path: NodePath
@export var sun_light_path: NodePath
@export var starts_evening: bool = false

var is_evening: bool = false
var _world_env: WorldEnvironment = null
var _sun: DirectionalLight3D = null

func _ready() -> void:
	add_to_group("environment_controller")
	_world_env = get_node_or_null(world_environment_path)
	_sun = get_node_or_null(sun_light_path)
	apply_time_of_day(starts_evening)

func toggle_time_of_day() -> void:
	apply_time_of_day(not is_evening)
	if is_evening:
		for sw in get_tree().get_nodes_in_group("light_switches"):
			if sw.has_method("set_lights_on"):
				sw.set_lights_on(true)

func apply_time_of_day(evening: bool) -> void:
	is_evening = evening
	if _sun != null:
		if is_evening:
			_sun.rotation_degrees = Vector3(-10.0, 238.0, 0.0)
			_sun.light_color = Color(0.55, 0.65, 0.90)
			_sun.light_energy = 0.22
		else:
			_sun.rotation_degrees = Vector3(-42.0, 212.0, 0.0)
			_sun.light_color = Color(1.0, 0.94, 0.85)
			_sun.light_energy = 1.32

	if _world_env != null and _world_env.environment != null:
		var env := _world_env.environment
		var sky_mat: ProceduralSkyMaterial = null
		if env.sky != null and env.sky.sky_material is ProceduralSkyMaterial:
			sky_mat = env.sky.sky_material as ProceduralSkyMaterial
		if is_evening:
			if sky_mat != null:
				sky_mat.sky_top_color = Color(0.06, 0.09, 0.18)
				sky_mat.sky_horizon_color = Color(0.24, 0.22, 0.30)
				sky_mat.ground_bottom_color = Color(0.05, 0.06, 0.08)
				sky_mat.ground_horizon_color = Color(0.16, 0.15, 0.20)
			env.ambient_light_energy = 0.24
			env.ambient_light_color = Color(0.32, 0.38, 0.56)
			env.tonemap_exposure = 1.05
		else:
			if sky_mat != null:
				sky_mat.sky_top_color = Color(0.34, 0.56, 0.84)
				sky_mat.sky_horizon_color = Color(0.84, 0.88, 0.92)
				sky_mat.ground_bottom_color = Color(0.28, 0.30, 0.27)
				sky_mat.ground_horizon_color = Color(0.76, 0.78, 0.76)
			env.ambient_light_energy = 0.36
			env.ambient_light_color = Color(0.88, 0.90, 0.94)
			env.tonemap_exposure = 0.90

	time_of_day_changed.emit("Evening" if is_evening else "Afternoon")
