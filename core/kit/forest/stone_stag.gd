extends Node3D
## Stone stag bridge (assets/shared/prefabs/forest/stone_stag.tscn, docs/recipes/deep-forest.md): builds
## the colliders from the baked meshes when the scene enters the tree. The body collider is the stag's
## low-poly mesh shrunk 0.35 m into the stone (footstep stone); the deck is a smooth invisible ribbon along
## the walk line (x = 0) with guard strips over the gap (footstep grass: it is walked on moss). Both come
## from gen_stone_stag.py next to the meshes; the visual mesh is in group nav_skip, so `wander walk`
## navigates the deck and the body collider.

@export var collide_mesh: Mesh
@export var deck_mesh: Mesh
@export var body_footstep := "stone"
@export var deck_footstep := "grass"


func _ready() -> void:
	_add_body("Body", collide_mesh, body_footstep)
	_add_body("Deck", deck_mesh, deck_footstep)


func _add_body(body_name: String, mesh: Mesh, footstep: String) -> void:
	if mesh == null:
		return
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(mesh.get_faces())
	var cs := CollisionShape3D.new()
	cs.shape = shape
	var body := StaticBody3D.new()
	body.name = body_name
	body.set_meta("footstep", footstep)
	body.add_child(cs)
	add_child(body)
