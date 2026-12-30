extends SceneTree

# Captures player-height rendered screenshots across key Showroom views.
const OUT_DIR := "/Users/hwang/.gemini/antigravity/brain/2089629a-024f-41c2-895a-c2e42f8906f5/screenshots"

func _init() -> void:
	call_deferred("_run")

func _wait_frames(n: int) -> void:
	for _i in range(n):
		await process_frame

func _snap(cam: Camera3D, filename: String, pos: Vector3, look_at_pt: Vector3) -> void:
	cam.global_position = pos
	cam.look_at(look_at_pt, Vector3.UP)
	await _wait_frames(6)
	var img := root.get_texture().get_image()
	if img == null:
		print("FAILED to grab image for ", filename)
		return
	var p := OUT_DIR + "/" + filename
	var err := img.save_png(p)
	print("Saved ", filename, " err=", err, " size=", img.get_width(), "x", img.get_height())

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	var packed: PackedScene = load("res://scenes/Main.tscn")
	var main: Node3D = packed.instantiate()
	root.add_child(main)
	await _wait_frames(8)

	# Hide Player HUD crosshair cleanly for architectural shots
	var hud := main.get_node_or_null("HUD")
	if hud:
		hud.visible = false
	var player := main.get_node_or_null("Player")
	if player:
		player.set_physics_process(false)
		player.set_process_unhandled_input(false)

	var cam := Camera3D.new()
	cam.fov = 66.0
	cam.near = 0.05
	cam.far = 160.0
	main.add_child(cam)
	cam.make_current()

	# Open Patio Slider slightly for indoor-outdoor view
	var house := main.get_node("ShowroomHouse")
	var patio_d := house.get_node_or_null("Interactive_Doors/Door_PatioSlider")
	if patio_d:
		patio_d.set_open_instant(true)

	# 1. Exterior South-West 3/4 street hero view
	await _snap(cam, "01_exterior_front.png", Vector3(13.5, 2.2, 22.8), Vector3(6.2, 2.3, 10.0))
	# 2. Foyer looking North into Great Room & Covered Patio
	await _snap(cam, "02_foyer_to_great_room.png", Vector3(9.6, 1.58, 12.1), Vector3(8.1, 1.45, 2.0))
	# 3. Great Room & Island Kitchen view
	await _snap(cam, "03_kitchen_dining.png", Vector3(9.5, 1.58, 3.6), Vector3(3.0, 1.15, 2.0))
	# 4. Primary Suite bedroom view
	await _snap(cam, "04_primary_bedroom.png", Vector3(11.1, 1.58, 3.7), Vector3(13.4, 0.8, 2.0))
	# 5. Primary Bath soaking tub & walk-in shower
	await _snap(cam, "05_primary_bath.png", Vector3(11.6, 1.58, 5.2), Vector3(13.3, 0.8, 6.6))
	# 6. Upstairs Flex Loft & Dual Workstation
	await _snap(cam, "06_upstairs_loft.png", Vector3(6.2, 4.64, 6.2), Vector3(7.9, 4.1, 0.8))
	# 7. Covered Back Patio looking South into Great Room
	await _snap(cam, "07_back_patio.png", Vector3(12.2, 1.65, -4.8), Vector3(8.2, 1.5, 1.8))

	# 9. Close-up: Blender Kitchen Sink (hollow basin, grid, faucet, soap dispenser)
	await _snap(cam, "09_closeup_kitchen_sink.png", Vector3(3.0, 1.52, 1.28), Vector3(3.0, 0.86, 0.45))
	# 10. Close-up: Kitchen Range & Fridge
	await _snap(cam, "10_closeup_kitchen_appliances.png", Vector3(2.45, 1.48, 2.55), Vector3(0.48, 0.95, 2.45))
	# 11. Close-up: Primary Bath Double Vanity Sinks
	await _snap(cam, "11_closeup_primary_vanity.png", Vector3(11.75, 1.48, 5.55), Vector3(10.72, 0.86, 5.55))
	# 12. Close-up: Powder Room Sink
	await _snap(cam, "12_closeup_powder_sink.png", Vector3(13.32, 1.48, 11.45), Vector3(13.32, 0.84, 10.62))
	# 13. Close-up: Shared Upstairs Full Bath (Alcove Tub/Shower + Double Vanity Sinks)
	await _snap(cam, "13_closeup_shared_bath.png", Vector3(2.95, 4.68, 5.85), Vector3(1.15, 3.85, 5.05))
	# 14. Close-up: Mudroom Washer & Dryer
	await _snap(cam, "14_closeup_laundry.png", Vector3(2.15, 1.38, 5.20), Vector3(0.55, 0.58, 5.18))
	# 15. Close-up: Sculpted EV Car Front 3/4 in Garage
	await _snap(cam, "15_closeup_car_front.png", Vector3(4.15, 1.28, 12.35), Vector3(1.75, 0.65, 9.95))
	# 16. Close-up: Sculpted EV Car Rear 3/4 in Garage
	await _snap(cam, "16_closeup_car_rear.png", Vector3(4.05, 1.28, 7.35), Vector3(1.75, 0.68, 9.95))
	# 17. Close-up: Indoor Potted Plant Individual Leaves
	await _snap(cam, "17_closeup_plant_leaves.png", Vector3(9.10, 1.22, 1.48), Vector3(9.95, 0.96, 0.78))
	# 18. Close-up: Outdoor Tree Branching & Leaves
	await _snap(cam, "18_closeup_tree_leaves.png", Vector3(14.5, 2.35, 18.9), Vector3(16.4, 2.65, 15.8))
	# 19. Close-up: Living Room Media Console & Coffee Table
	await _snap(cam, "19_closeup_living.png", Vector3(9.15, 1.35, 6.25), Vector3(6.95, 0.65, 5.10))

	# 8. Evening mood Exterior view
	var env_ctrl := main.get_node_or_null("EnvironmentController")
	if env_ctrl:
		env_ctrl.apply_time_of_day(true)
	await _snap(cam, "08_evening_exterior.png", Vector3(13.5, 2.2, 22.8), Vector3(6.2, 2.3, 10.0))

	quit(0)
