class_name ArmChargeData
extends Resource
## Baked from em/prototype.html by gen/bake_charge.mjs: the field map and a calm, already living charge state.
@export var field: PackedByteArray      ## float32, 6 x 128 x 128: b.xyz, then d/dx of each
@export var state: PackedByteArray      ## float32, q (3x512x12), u (same), v (3x512x13)
@export var sx := 0.0                   ## ship over the map, metres, when the state was taken
@export var sz := 0.0
@export var turn := 0.0                 ## Halo's turn then, radians
