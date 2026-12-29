extends SceneTree
# Local movie-mode project, compatibility renderer. No external assets.
var actor: Node3D
var portal: MeshInstance3D
var limbs: Array[MeshInstance3D] = []
var spec: Dictionary
var n := 0
func mesh(parent: Node3D, shape: Mesh, pos: Vector3, scale_v: Vector3, color: Color, emit := false) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = shape
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	if emit:
		mat.emission_enabled = true
		mat.emission = color
	m.material_override = mat
	parent.add_child(m)
	m.position = pos
	m.scale = scale_v
	return m
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	spec = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var colors := {"cyan":["#081522","#4bd9dc","#263851"],"amber":["#1d131d","#ffb65b","#493348"],"violet":["#11132a","#b39aff","#39375c"]}
	var pal: Array = colors[spec.palette]
	var world := Node3D.new()
	root.add_child(world)
	mesh(world,BoxMesh.new(),Vector3(0,-.2,0),Vector3(14,.4,14),Color(pal[0]))
	for i in range(7):
		mesh(world,BoxMesh.new(),Vector3(-4+i*1.4,1,3),Vector3(.4,2+(i%2),.7),Color(pal[2]))
	var ring := TorusMesh.new()
	ring.inner_radius = .85
	ring.outer_radius = 1.0
	portal = mesh(world,ring,Vector3(1.6,1.55,0),Vector3.ONE,Color(pal[1]),true)
	portal.rotation.x = PI/2
	actor = Node3D.new()
	world.add_child(actor)
	mesh(actor,SphereMesh.new(),Vector3(0,1.05,0),Vector3(.6,1.0,.45),Color(pal[2]))
	mesh(actor,SphereMesh.new(),Vector3(0,1.72,0),Vector3(.48,.54,.48),Color(pal[2]))
	mesh(actor,SphereMesh.new(),Vector3(0,1.72,-.22),Vector3(.35,.1,.1),Color(pal[1]),true)
	for j in range(2):
		var sign_v: int = 2*j-1
		limbs.append(mesh(actor,BoxMesh.new(),Vector3(sign_v*.13,.4,0),Vector3(.17,.65,.18),Color(pal[2])))
		limbs.append(mesh(actor,SphereMesh.new(),Vector3(sign_v*.33,1.08,0),Vector3(.18,.59,.19),Color(pal[2])))
	var camera := Camera3D.new()
	world.add_child(camera)
	camera.position = Vector3(0,3.6,-9)
	camera.look_at_from_position(Vector3(0,3.6,-9),Vector3(0,1.35,0))
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 8.8
	camera.current = true
	var light := DirectionalLight3D.new()
	world.add_child(light)
	light.rotation_degrees = Vector3(-40,-30,0)
	light.light_energy = 1.8
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(pal[0])
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("#819ac2")
	env.environment.ambient_light_energy = .7
	world.add_child(env)
func _process(_delta: float) -> bool:
	var total: int = ceili(float(spec.duration)*float(spec.fps))
	var t: float = clampf(float(n)/maxi(1,total-1),0,1)
	var ease := t*t*(3-2*t)
	var gait := sin(t*PI*6)*(1-t)
	var reach := maxf(0,(t-.42)/.58)
	actor.position.x = -2+2.3*ease
	for j in range(2):
		var sign_v := 2*j-1
		limbs[2*j].rotation.x = sign_v*gait*.8
		limbs[2*j+1].rotation.z = -sign_v*(.2+reach*(1.25 if j else .1))
	portal.scale.x = .22+.78*ease
	n += 1
	return false
