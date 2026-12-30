extends CharacterBody3D

signal room_changed(room_name: String, floor_label: String)
signal prompt_changed(text: String)

@export var walk_speed: float = 3.2
@export var sprint_speed: float = 5.4
@export var mouse_sensitivity: float = 0.0022
@export var gravity: float = 18.0
@export var spawn_position: Vector3 = Vector3(9.2, 0.05, 16.5)
@export var spawn_yaw: float = 0.0

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D
@onready var interact_ray: RayCast3D = $Head/Camera3D/InteractRay

var _pitch: float = 0.0
var _current_target: Node = null
var _last_room: String = ""
var _last_floor: String = ""
var _last_prompt: String = ""
var _mouse_captured: bool = false
var _env_controller: Node = null

func _ready() -> void:
	floor_max_angle = deg_to_rad(46.0)
	floor_snap_length = 0.25
	reset_to_spawn()
	_env_controller = get_tree().get_first_node_in_group("environment_controller")
	if DisplayServer.get_name() != "headless":
		_set_mouse_captured(true)
	_update_room_label(true)

func reset_to_spawn() -> void:
	global_position = spawn_position
	velocity = Vector3.ZERO
	rotation.y = spawn_yaw
	_pitch = 0.0
	if head:
		head.rotation.x = 0.0

func _set_mouse_captured(captured: bool) -> void:
	_mouse_captured = captured
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if captured else Input.MOUSE_MODE_VISIBLE

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and _mouse_captured:
		rotate_y(-event.relative.x * mouse_sensitivity)
		_pitch = clamp(_pitch - event.relative.y * mouse_sensitivity, deg_to_rad(-82.0), deg_to_rad(82.0))
		head.rotation.x = _pitch
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if not _mouse_captured and DisplayServer.get_name() != "headless":
			_set_mouse_captured(true)
		elif _current_target != null:
			_trigger_interact()
	elif event.is_action_pressed("toggle_mouse") or event.is_action_pressed("ui_cancel"):
		_set_mouse_captured(not _mouse_captured)
	elif event.is_action_pressed("interact"):
		_trigger_interact()
	elif event.is_action_pressed("toggle_time"):
		if _env_controller == null:
			_env_controller = get_tree().get_first_node_in_group("environment_controller")
		if _env_controller and _env_controller.has_method("toggle_time_of_day"):
			_env_controller.toggle_time_of_day()
	elif event.is_action_pressed("reset_spawn"):
		reset_to_spawn()

func _trigger_interact() -> void:
	if _current_target != null and _current_target.has_method("interact"):
		_current_target.interact()
		_update_interact_prompt()

func _physics_process(delta: float) -> void:
	var input_vec := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (transform.basis * Vector3(input_vec.x, 0.0, input_vec.y)).normalized()
	var speed := sprint_speed if Input.is_action_pressed("sprint") else walk_speed
	if direction != Vector3.ZERO:
		velocity.x = direction.x * speed
		velocity.z = direction.z * speed
	else:
		velocity.x = move_toward(velocity.x, 0.0, speed * 10.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, speed * 10.0 * delta)

	if not is_on_floor():
		velocity.y -= gravity * delta
	else:
		velocity.y = 0.0

	move_and_slide()
	_update_interact_prompt()
	_update_room_label(false)

func _find_interactable(collider: Object) -> Node:
	if collider == null or not (collider is Node):
		return null
	var node := collider as Node
	var depth := 0
	while node != null and depth < 6:
		if node.has_method("interact") and node.has_method("get_prompt"):
			return node
		node = node.get_parent()
		depth += 1
	return null

func _update_interact_prompt() -> void:
	if interact_ray == null:
		return
	interact_ray.force_raycast_update()
	var target: Node = null
	if interact_ray.is_colliding():
		target = _find_interactable(interact_ray.get_collider())
	_current_target = target
	var text := ""
	if target != null:
		text = str(target.get_prompt())
	if text != _last_prompt:
		_last_prompt = text
		prompt_changed.emit(text)

func _update_room_label(force: bool) -> void:
	var info := get_current_room_info(global_position)
	var room: String = info[0]
	var fl: String = info[1]
	if force or room != _last_room or fl != _last_floor:
		_last_room = room
		_last_floor = fl
		room_changed.emit(room, fl)

func get_current_room_name() -> String:
	return get_current_room_info(global_position)[0]

static func get_current_room_info(pos: Vector3) -> Array[String]:
	var x := pos.x
	var y := pos.y
	var z := pos.z
	# Outside
	if x < 0.0 or x > 14.4 or z < 0.0 or z > 13.0:
		if x >= 4.5 and x <= 14.1 and z >= -3.5 and z < 0.0:
			return ["Covered Back Patio", "Exterior"]
		if x >= 7.3 and x <= 10.9 and z > 13.0 and z <= 15.1:
			return ["Front Entry Porch", "Exterior"]
		if x >= -0.6 and x <= 6.9 and z > 13.0 and z <= 21.2:
			return ["Driveway", "Exterior"]
		return ["Yard / Exterior", "Exterior"]

	# Stairwell mid-height check
	if x >= 6.24 and x <= 8.84 and z >= 7.08 and z <= 10.70 and y >= 0.45 and y < 2.85:
		return ["Staircase", "Between Floors"]

	# Upper Floor
	if y >= 2.65:
		if x <= 4.55 and z <= 4.25:
			return ["Bedroom 3", "Floor 2"]
		if x <= 4.55 and z > 4.25 and z <= 6.66:
			return ["Shared Full Bath", "Floor 2"]
		if x <= 3.55 and z > 6.66 and z <= 8.38:
			return ["Bedroom 2 Walk-In Closet", "Floor 2"]
		if x > 3.55 and x <= 4.55 and z > 6.66 and z <= 8.38:
			return ["Hall Linen Closet", "Floor 2"]
		if x <= 4.55 and z > 8.38:
			return ["Bedroom 2", "Floor 2"]
		if x > 4.55 and x <= 6.30 and z > 4.20:
			return ["Upper Hallway", "Floor 2"]
		if x > 6.30 and z > 10.70:
			return ["Upper Landing & Reading Nook", "Floor 2"]
		return ["Flex Loft & Workspace", "Floor 2"]

	# Ground Floor
	if x <= 6.28 and z >= 6.52:
		return ["2-Car Garage", "Floor 1"]
	if x <= 3.58 and z >= 4.24 and z < 6.52:
		return ["Mudroom & Laundry", "Floor 1"]
	if x > 3.58 and x <= 6.28 and z >= 4.24 and z < 6.52:
		return ["Walk-In Pantry", "Floor 1"]
	if x <= 6.20 and z < 4.24:
		return ["Island Kitchen", "Floor 1"]
	if x >= 10.46 and z < 4.58:
		return ["Primary Bedroom", "Floor 1"]
	if x >= 10.46 and z >= 4.58 and z < 7.50:
		return ["Primary Full Bath", "Floor 1"]
	if x >= 10.46 and z >= 7.50 and z < 9.48:
		return ["Primary Walk-In Closet", "Floor 1"]
	if x >= 12.08 and z >= 10.34:
		return ["Guest Powder Room", "Floor 1"]
	if x >= 10.46 and z >= 9.48 and z < 10.84 and x < 12.08:
		return ["Coat Closet", "Floor 1"]
	if x > 6.20 and z < 3.25:
		return ["Dining Area", "Floor 1"]
	if x > 6.20 and z >= 3.25 and z < 7.15:
		return ["Great Room / Living", "Floor 1"]
	if x >= 8.75 and x <= 10.46 and z >= 7.15 and z < 10.70:
		return ["Main Gallery Hall", "Floor 1"]
	return ["Entry Foyer", "Floor 1"]
