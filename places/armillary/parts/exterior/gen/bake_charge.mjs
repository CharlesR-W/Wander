// node gen/bake_charge.mjs   -> data/charge.tres (and, with a path argument, a rain-free 4 s comparison for the GPU port)
import fs from 'node:fs';
const html = fs.readFileSync(new URL('../../../em/prototype.html', import.meta.url), 'utf8');
let src = html.match(/<script id="physics">([\s\S]*?)<\/script>/)[1];
for (const [a, b] of [["n2, 70,", "n2, 77.4,"], ["n3, 98,", "n3, 115.4,"], ["n1, 128,", "n1, 144,"]]) { if (!src.includes(a)) throw a; src = src.replace(a, b); }   // form v8 radii
const makeEM = new Function(src + '\nreturn makeEM;')();
const S = makeEM(); S.auto = false; S.step(45);
const pack = S => Buffer.concat(['q','u','v'].flatMap(k => S.loops.map(L => Buffer.from(L[k].buffer, L[k].byteOffset, L[k].byteLength))));
const field = Buffer.concat(S.F.map(a => Buffer.from(a.buffer, a.byteOffset, a.byteLength)));
fs.writeFileSync(new URL('../data/charge.tres', import.meta.url), `[gd_resource type="Resource" script_class="ArmChargeData" format=4]

[ext_resource type="Script" path="res://places/armillary/parts/exterior/charge_data.gd" id="1"]

[resource]
script = ExtResource("1")
field = PackedByteArray("${field.toString('base64')}")
state = PackedByteArray("${pack(S).toString('base64')}")
sx = ${S.x}
sz = ${S.z}
turn = ${S.turn}
`);
console.log('field', field.length, 'state', pack(S).length, 'turn deg', S.turn*57.3);
if (process.argv[2]) { S.P.rain = 0; S.step(4); fs.writeFileSync(process.argv[2], pack(S)); console.log('x', S.x, 'turn', S.turn); }
