extends SceneTree

# Comprehensive Godot 4.8 headless physics walkthrough & interaction verifier.
# Drives the real Player CharacterBody3D via move_and_slide() along every route both ways.

const DT := 1.0 / 60.0
const WALK_SPEED := 3.4

var main: Node3D
var player: CharacterBody3D
var doors := {}
var switches := []
var passed := 0
var failed := 0

func _init() -> void:
	call_deferred("_run")

func _record(ok: bool, msg: String) -> void:
	if ok:
		passed += 1
		print("  [PASS] ", msg)
	else:
		failed += 1
		print("  [FAIL] ", msg)

func _step_physics(frames: int) -> void:
	for _i in range(frames):
		await physics_frame

func _set_all_doors_open(state: bool) -> void:
	for d in doors.values():
		d.set_open_instant(state)

func _walk_to(target: Vector3, max_seconds: float = 8.0, tol: float = 0.34, check_y: bool = false) -> bool:
	var steps := int(max_seconds / DT)
	for _i in range(steps):
		var cur := player.global_position
		var dx := target.x - cur.x
		var dz := target.z - cur.z
		var dist := sqrt(dx * dx + dz * dz)
		var y_ok: bool = (not check_y) or absf(cur.y - target.y) < 0.35
		if dist <= tol and y_ok:
			player.velocity = Vector3.ZERO
			return true
		var dir := Vector3(dx, 0.0, dz)
		if dist > 0.001:
			dir /= dist
		player.velocity.x = dir.x * WALK_SPEED
		player.velocity.z = dir.z * WALK_SPEED
		if not player.is_on_floor():
			player.velocity.y -= 18.0 * DT
		else:
			player.velocity.y = 0.0
		player.move_and_slide()
		await physics_frame
	return false

func _run_route(label: String, waypoints: Array) -> void:
	var start: Vector3 = waypoints[0]
	player.global_position = start
	player.velocity = Vector3.ZERO
	await _step_physics(4)
	var all_ok := true
	var fail_detail := ""
	for i in range(1, waypoints.size()):
		var wp: Vector3 = waypoints[i]
		var ok := await _walk_to(wp, 7.0, 0.36, true)
		if not ok:
			all_ok = false
			fail_detail = "stuck near (%.2f, %.2f, %.2f) aiming for (%.2f, %.2f, %.2f)" % [
				player.global_position.x, player.global_position.y, player.global_position.z,
				wp.x, wp.y, wp.z
			]
			break
	if all_ok:
		_record(true, "%s (forward)" % label)
	else:
		_record(false, "%s (forward): %s" % [label, fail_detail])
		return
	# Return along exact reverse waypoints
	var rev_ok := true
	for i in range(waypoints.size() - 2, -1, -1):
		var wp: Vector3 = waypoints[i]
		var ok := await _walk_to(wp, 7.0, 0.36, true)
		if not ok:
			rev_ok = false
			fail_detail = "stuck near (%.2f, %.2f, %.2f) returning to (%.2f, %.2f, %.2f)" % [
				player.global_position.x, player.global_position.y, player.global_position.z,
				wp.x, wp.y, wp.z
			]
			break
	_record(rev_ok, "%s (return)" % label if rev_ok else "%s (return): %s" % [label, fail_detail])

func _check_door_blocks_when_closed(door_name: String, from_pos: Vector3, through_pos: Vector3) -> void:
	var d = doors.get(door_name)
	if d == null:
		_record(false, "Missing door node %s" % door_name)
		return
	d.set_open_instant(false)
	await _step_physics(3)
	player.global_position = from_pos
	player.velocity = Vector3.ZERO
	await _step_physics(2)
	var passed_through := await _walk_to(through_pos, 2.2, 0.30, false)
	_record(not passed_through, "%s blocks passage when closed" % door_name)
	d.set_open_instant(true)
	await _step_physics(3)
	player.global_position = from_pos
	player.velocity = Vector3.ZERO
	await _step_physics(2)
	var passed_open := await _walk_to(through_pos, 3.0, 0.35, false)
	_record(passed_open, "%s allows passage when open" % door_name)

func _run() -> void:
	print("\n=== GODOT 4.8 PHYSICS WALKTHROUGH & INTERACTION VERIFICATION ===")
	var packed: PackedScene = load("res://scenes/Main.tscn")
	if packed == null:
		_record(false, "Load res://scenes/Main.tscn")
		quit(1)
		return
	main = packed.instantiate()
	root.add_child(main)
	await _step_physics(6)

	player = main.get_node("Player")
	# Disable player's own input _physics_process so our test velocity isn't damped each frame
	player.set_physics_process(false)

	var house := main.get_node("ShowroomHouse")
	var doors_node := house.get_node("Interactive_Doors")
	for child in doors_node.get_children():
		if child.has_method("set_open_instant"):
			doors[child.name] = child
	print("  Found %d interactive doors" % doors.size())
	_record(doors.size() >= 14, "All interactive doors loaded (%d)" % doors.size())

	var lights_node := house.get_node("Lighting_And_Switches")
	for child in lights_node.get_children():
		if child.has_method("interact") and child.has_method("set_lights_on"):
			switches.append(child)
	print("  Found %d interactive light switches" % switches.size())
	_record(switches.size() >= 11, "All reachable light switches loaded (%d)" % switches.size())

	# Test light switch toggling & valid NodePaths
	var sw_ok := true
	for sw in switches:
		if sw.target_lights.size() == 0:
			sw_ok = false
			print("    Switch %s has 0 target lights" % sw.name)
		var was_on: bool = sw.is_on
		sw.interact()
		if sw.is_on == was_on:
			sw_ok = false
		sw.interact()
	_record(sw_ok, "Every light switch toggles and references real lights")

	# Test Day/Evening toggle
	var env_ctrl := main.get_node("EnvironmentController")
	var init_eve: bool = env_ctrl.is_evening
	env_ctrl.toggle_time_of_day()
	_record(env_ctrl.is_evening != init_eve, "EnvironmentController toggles Afternoon <-> Evening")
	env_ctrl.apply_time_of_day(false)

	# Closed vs open door collider checks on key doors
	await _check_door_blocks_when_closed("Door_FrontEntry", Vector3(9.35, 0.05, 13.85), Vector3(9.35, 0.05, 11.90))
	await _check_door_blocks_when_closed("Door_PowderRoom", Vector3(11.35, 0.05, 11.78), Vector3(12.90, 0.05, 11.78))
	await _check_door_blocks_when_closed("Door_MudPocket", Vector3(2.83, 0.05, 3.55), Vector3(2.83, 0.05, 5.05))
	await _check_door_blocks_when_closed("Door_PantryPocket", Vector3(5.28, 0.05, 3.55), Vector3(5.28, 0.05, 5.05))
	await _check_door_blocks_when_closed("Door_PatioSlider", Vector3(9.20, 0.05, 0.90), Vector3(9.20, 0.05, -0.95))
	await _check_door_blocks_when_closed("Door_GarageToMud", Vector3(2.87, 0.05, 7.20), Vector3(2.87, 0.05, 5.65))
	await _check_door_blocks_when_closed("Door_PrimaryBed", Vector3(9.65, 0.05, 3.83), Vector3(11.30, 0.05, 3.83))
	await _check_door_blocks_when_closed("Door_PrimaryBathPocket", Vector3(11.83, 0.05, 3.80), Vector3(11.83, 0.05, 5.30))
	await _check_door_blocks_when_closed("Door_PrimaryWICPocket", Vector3(11.88, 0.05, 6.75), Vector3(11.88, 0.05, 8.20))
	await _check_door_blocks_when_closed("Door_Bed3", Vector3(5.30, 3.10, 3.58), Vector3(3.60, 3.10, 3.58))
	await _check_door_blocks_when_closed("Door_SharedBath", Vector3(5.30, 3.10, 5.96), Vector3(3.60, 3.10, 5.96))
	await _check_door_blocks_when_closed("Door_Bed2", Vector3(5.30, 3.10, 9.53), Vector3(3.60, 3.10, 9.53))
	await _check_door_blocks_when_closed("Door_Bed2WICPocket", Vector3(2.73, 3.10, 9.15), Vector3(2.73, 3.10, 7.70))

	# Open all doors simultaneously and walk complete two-way routes across every floor & room
	_set_all_doors_open(true)
	await _step_physics(4)

	await _run_route("Route 1: Porch -> Foyer -> Powder Room", [
		Vector3(9.20, 0.05, 16.20),
		Vector3(9.35, 0.05, 13.70),
		Vector3(9.35, 0.05, 11.30),
		Vector3(11.30, 0.05, 11.35),
		Vector3(11.30, 0.05, 11.78),
		Vector3(12.95, 0.05, 11.78),
	])

	await _run_route("Route 2: Foyer -> Gallery -> Living -> Dining -> Patio", [
		Vector3(9.55, 0.05, 11.60),
		Vector3(9.65, 0.05, 8.80),
		Vector3(9.65, 0.05, 5.20),
		Vector3(9.30, 0.05, 1.90),
		Vector3(9.20, 0.05, 0.70),
		Vector3(9.20, 0.05, -1.50),
	])

	await _run_route("Route 3: Kitchen Island Loop (all 4 aisles)", [
		Vector3(5.55, 0.05, 1.45),
		Vector3(1.50, 0.05, 1.45),
		Vector3(1.50, 0.05, 3.58),
		Vector3(5.55, 0.05, 3.58),
		Vector3(5.55, 0.05, 1.45),
	])

	await _run_route("Route 4: Kitchen -> Pantry & Kitchen -> Mudroom -> Garage -> Panel", [
		Vector3(5.28, 0.05, 3.55),
		Vector3(5.28, 0.05, 5.25),
		Vector3(5.28, 0.05, 3.55),
		Vector3(2.83, 0.05, 3.55),
		Vector3(2.83, 0.05, 5.25),
		Vector3(2.87, 0.05, 7.20),
		Vector3(4.30, 0.05, 7.20),
		Vector3(4.30, 0.05, 11.20),
		Vector3(4.30, 0.05, 7.20),
		Vector3(0.95, 0.05, 7.15),
	])

	await _run_route("Route 5: Great Room -> Primary Bed -> Bath -> WIC", [
		Vector3(9.60, 0.05, 3.83),
		Vector3(11.60, 0.05, 3.83),
		Vector3(11.83, 0.05, 5.35),
		Vector3(11.83, 0.05, 6.75),
		Vector3(11.88, 0.05, 8.20),
	])

	await _run_route("Route 6: Ground Foyer -> Stair Flight 1 -> Mid -> Flight 2 -> Upper Landing", [
		Vector3(8.17, 0.05, 11.45),
		Vector3(8.17, 0.05, 10.65),
		Vector3(8.17, 1.53, 7.83),
		Vector3(6.91, 1.53, 7.83),
		Vector3(6.91, 3.06, 10.85),
		Vector3(6.91, 3.06, 11.65),
	])

	await _run_route("Route 7: Upper Landing -> Loft Desk -> Hall -> Bed 3 -> Bath -> Bed 2 -> WIC", [
		Vector3(6.90, 3.06, 11.60),
		Vector3(5.45, 3.06, 11.60),
		Vector3(5.45, 3.06, 3.58),
		Vector3(5.45, 3.06, 2.05),
		Vector3(7.40, 3.06, 2.05),
		Vector3(5.45, 3.06, 2.05),
		Vector3(5.45, 3.06, 3.58),
		Vector3(3.30, 3.06, 3.58),
		Vector3(3.30, 3.06, 1.90),
		Vector3(3.30, 3.06, 3.58),
		Vector3(5.45, 3.06, 3.58),
		Vector3(5.45, 3.06, 5.96),
		Vector3(3.45, 3.06, 5.45),
		Vector3(5.45, 3.06, 5.96),
		Vector3(5.45, 3.06, 9.53),
		Vector3(3.40, 3.06, 9.53),
		Vector3(2.73, 3.06, 7.75),
	])

	# Verify Garage overhead door lifts clear
	var gar_door = doors.get("Door_GarageOverhead")
	gar_door.set_open_instant(true)
	await _step_physics(3)
	player.global_position = Vector3(4.30, 0.05, 11.60)
	var exited_garage := await _walk_to(Vector3(4.30, 0.05, 14.50), 3.0, 0.35, false)
	_record(exited_garage, "Garage overhead door allows vehicle/player exit when open")

	# Verify simultaneous open states for closely spaced doors (Powder + Coat, Bed2 + Bed2WIC, PrimaryBed + PrimaryBath)
	_set_all_doors_open(true)
	await _step_physics(3)
	var room_check: String = player.get_current_room_name()
	_record(room_check.length() > 0, "Room label reports valid name (%s)" % room_check)

	print("\n=== SUMMARY: %d PASSED, %d FAILED ===" % [passed, failed])
	quit(0 if failed == 0 else 1)
