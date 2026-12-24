# Drawing a frame

What the game's render thread does most often while it draws a level, read from the functions themselves. Field offsets
are in the [layouts](../../config/layouts/borderlands2.txt).

## Which triangles

- `Frustum_TestBox` (`0x00504010`) answers two bits about a box given by its centre and half size: some of it is inside
  the view, some of it is outside. Planes come in groups of four, and a count that does not fill the last group still
  tests all four.
- A large static mesh keeps its triangles in a tree with four children to a node. `IndexRangeTree_CollectInFrustum`
  (`0x005ca0c0`) adds the index ranges of the leaves in view to an array; once a node is wholly inside,
  `IndexRangeTree_CollectAll` (`0x005c2930`) takes the rest of it untested. `IndexRangeTree_AddRange` (`0x005bdc20`) makes
  the last range longer when the new one continues it; two triangle strips are joined by four extra indices.
- `StaticDrawList_DrawVisible` (`0x00bd4800`) walks a list sorted by material. Each material holds its meshes and their
  numbers, and a mesh is drawn when the view's visibility byte of its number is set.

## Materials

- A drawing thread asks a material's proxy for a parameter by name: `MaterialInstanceProxy_FindVector` (`0x0061fc20`),
  `MaterialInstanceProxy_FindScalar` (`0x0061fb40`) and `MaterialInstanceProxy_FindTexture` (`0x0061fd00`) search their own
  short arrays, then the parent's proxy, and so on. The parents end at a plain material (`0x005fd960`, `0x005fd880`,
  `0x005fd8f0`), which has none, except the colour of selected things.
- An instance and a plain material each have three proxies, and `MaterialInstance_ChooseProxy` (`0x006093c0`) or
  `Material_ChooseProxy` (`0x005e3790`) picks the plain, selected or hovered one.
- `MaterialUses_OnlyBit` (`0x0055ae50`) and `MaterialUses_SetBit` (`0x0054c760`) work on 128-bit sets of material features.

## The Direct3D 9 device

- Shader constants wait in the device object with the first and last changed register (`0x00eecc60`, `0x00eecd80`, and the
  same behind `0x00eeceb0`, `0x00eecec0`). `D3D9Device_DrawIndexed` (`0x00ef0960`) sends what changed
  (`0x00eedae0`, `0x00eedbb0`) before it draws.
- `LocalVertexFactoryConstants_SetMesh` (`0x005ec6d0`) sets the constants of one mesh: its matrices, moved by the view's
  shift, and the sign of its winding. The last four are only of use with a decal's scale but are always set.
- `D3D9Device_SetSampler` (`0x00eec910`) sets ten sampler states and the texture for every texture of every draw, and
  `D3D9Device_SetRasterState` (`0x00eee7c0`), `D3D9Device_SetScissor` (`0x00eec780`) and `D3D9Device_SetVertexStream`
  (`0x00eec580`) are as direct: nothing checks whether the state is already set.
