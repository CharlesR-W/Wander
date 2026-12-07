extends Area3D
## Cavern wing: big, still reverb for 3D sounds inside this Area3D (footsteps, door hiss, the floods' and
## lamps' hum). The project has no bus layout with a reverb bus, so this adds one bus at runtime
## (once, shared by any other instance) and routes this area's reverb to it. Give it CollisionShape3D(s).
## No per-frame cost.

@export var bus_name := &"CavernReverb"
@export_range(0.0, 1.0) var room_size := 0.92
@export_range(0.0, 1.0) var damping := 0.35
@export_range(0.0, 1.0) var wet := 0.45
@export_range(0.0, 1.0) var amount := 0.7

func _ready() -> void:
	if AudioServer.get_bus_index(bus_name) < 0:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus_name)
		AudioServer.set_bus_send(i, &"Master")
		var r := AudioEffectReverb.new()
		r.room_size = room_size
		r.damping = damping
		r.spread = 0.8
		r.predelay_msec = 60.0
		r.predelay_feedback = 0.3
		r.hipass = 0.1
		r.dry = 0.0
		r.wet = wet
		AudioServer.add_bus_effect(i, r)
	reverb_bus_enabled = true
	reverb_bus_name = bus_name
	reverb_bus_amount = amount
	reverb_bus_uniformity = 0.4
