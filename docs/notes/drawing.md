# Drawing a frame

What the game's render thread does most often while it draws a level, read from the functions themselves. Field offsets
are in the [layouts](../../config/layouts/borderlands2.txt).

## Which triangles

- `Frustum_TestBox` (`0x00504010`) answers two bits about a box given by its centre and half size: some of it is inside
  the view, some of it is outside. Planes come in groups of four, and a count that does not fill the last group still
  tests all four.
- `Frustum_TouchesBox` (`0x005041e0`) answers only whether some of the box is inside, and `Frustum_ClassifyBox`
  (`0x00504340`) whether it is outside, crossing or wholly inside.
- `PrimitiveProxy_IsShownIn` (`0x0063f9b0`) and `PrimitiveProxy_CastsShadowIn` (`0x0063fa60`) decide from an object's flags
  and its owner whether a view shows it. `StaticMeshVisibility_Add` (`0x00bdabb0`) then marks the numbers of its static
  meshes that are within their distances in the view's visibility bytes.
- A large static mesh keeps its triangles in a tree with four children to a node. `IndexRangeTree_CollectInFrustum`
  (`0x005ca0c0`) adds the index ranges of the leaves in view to an array; once a node is wholly inside,
  `IndexRangeTree_CollectAll` (`0x005c2930`) takes the rest of it untested. `IndexRangeTree_AddRange` (`0x005bdc20`) makes
  the last range longer when the new one continues it; two triangle strips are joined by four extra indices.
- `StaticDrawList_DrawVisible` (`0x00bd4800`) walks a list sorted by material. Each material holds its meshes and their
  numbers, and a mesh is drawn when the view's visibility byte of its number is set. The compiler made 27 more copies of
  it, one for each way of drawing (`StaticDrawList_DrawVisible_*`), alike in every byte but the calls.

## Materials

- A drawing thread asks a material's proxy for a parameter by name: `MaterialInstanceProxy_FindVector` (`0x0061fc20`),
  `MaterialInstanceProxy_FindScalar` (`0x0061fb40`) and `MaterialInstanceProxy_FindTexture` (`0x0061fd00`) search their own
  short arrays, then the parent's proxy, and so on. The parents end at a plain material (`0x005fd960`, `0x005fd880`,
  `0x005fd8f0`), which has none, except the colour of selected things.
- An instance and a plain material each have three proxies, and `MaterialInstance_ChooseProxy` (`0x006093c0`) or
  `Material_ChooseProxy` (`0x005e3790`) picks the plain, selected or hovered one.
- `MaterialUses_OnlyBit` (`0x0055ae50`) and `MaterialUses_SetBit` (`0x0054c760`) work on 128-bit sets of material features.

- A material's shader constants come in two steps: `MaterialValues_Update` (`0x00641a90`) works out the values when they
  have aged, then the second half of the function that sets a shader's (`0x00b286d0` for pixels, `0x00b28ba0` for
  vertices) copies them to registers and sets the textures.

## The Direct3D 9 device

- Shader constants wait in the device object with the first and last changed register (`0x00eecc60`, `0x00eecd80`, and the
  same behind `0x00eeceb0`, `0x00eecec0`). `D3D9Device_DrawIndexed` (`0x00ef0960`) sends what changed
  (`0x00eedae0`, `0x00eedbb0`) before it draws.
- `D3D9Device_DrawIndexedFromMemory` (`0x00ef0cf0`) copies the caller's vertices and indices into the device's own
  dynamic buffers and draws from those; it is not Direct3D's draw from memory. Every pass over the whole picture draws
  its rectangle this way, two triangles with the indices 0 1 3, 0 3 2.
- `LocalVertexFactoryConstants_SetMesh` (`0x005ec6d0`) sets the constants of one mesh: its matrices, moved by the view's
  shift, and the sign of its winding. The last four are only of use with a decal's scale but are always set.
- `D3D9Device_SetSampler` (`0x00eec910`) sets ten sampler states and the texture for every texture of every draw, and
  `D3D9Device_SetRasterState` (`0x00eee7c0`), `D3D9Device_SetScissor` (`0x00eec780`) and `D3D9Device_SetVertexStream`
  (`0x00eec580`) are as direct: nothing checks whether the state is already set. The same goes for
  `D3D9Device_SetDepthState` (`0x00eed160`), `D3D9Device_SetStencilState` (`0x00eed1c0`) and `D3D9Device_SetBlendState`
  (`0x00eed300`), each of which copies a state object's words to 3, 13 and 12 render states.
- `D3D9Device_SetTargets` (`0x00ef0710`) takes all 20 textures off first, since a target may be one of them;
  `D3D9Device_ClearPixelTextures` (`0x00eef420`) and `D3D9Device_ClearVertexTextures` (`0x00eef450`) do so for one kind.

## The passes of a frame

`SceneRenderer_BeginGroup` (`0x00bfbf00`) draws the world, then what lies in front of it, in this order:

1. `SceneRenderer_PrePass` (`0x00bfbde0`): the depth of every large opaque mesh, no colour. Skipped when the renderer's word
   at `0xcc` is 0, which its constructor decides (`SceneRenderer_ChoosesPrePass`, `0x00bf9cb8`): the setting
   DirectionalLightmaps is on and lighting is shown.
2. `SceneRenderer_BeginOcclusionTests` (`0x00bc2490`): the boxes the graphics chip is asked about, against that depth.
3. `SceneRenderer_BasePass` (`0x00bf8800`): every opaque mesh with its material, testing and writing depth.

After it come the shadow maps, each laid over the picture in turn, and the lights, which draw the lit meshes once more and
add to the colour. So a mesh is drawn three times before anything transparent, and again for every shadow it casts.

## Occlusion

- An object is drawn when the graphics chip saw some of its box in an earlier frame. `OcclusionHistory` keeps one set of
  queries a frame for as many frames as there are graphics chips and one more, or for one frame with a single chip
  (`OcclusionHistory_Construct`, `0x0059a0b0`, reads `g_GraphicsChips`, `0x019bae5c`). `OcclusionHistory_Answer` (`0x005983d0`)
  reads the oldest set, and `D3D9Device_QueryResult` (`0x00efc140`) asks until the answer is there.
- So with one chip the drawing thread waits at the first answer until the chip has finished the frame before.
- With more frames kept, an object that has just come into view can be hidden for one frame by an answer from before.

The lights are `SceneRenderer_Lights` (`0x00bfb2a0`). For one light, `SceneRenderer_LightShadows` (`0x00bfab10`) lists the
shadows that are seen, sorts them, and takes them one at a time: `SceneTargets_BeginShadowMap` (`0x00bd0d40`) sets one of two
targets, a larger one for the shadow of a whole scene, `Shadow_DrawMap` (`0x00bf8c10`) draws the casters,
`SceneTargets_EndShadowMap` (`0x00bd0e60`) copies out the part that was drawn, and `SceneRenderer_LayShadowOnPicture`
(`0x00befa30`) sets the picture as target again and darkens it, by the stencil. So the target changes twice for each shadow. A
shadow keeps its size at `0xf0`, its place within the map at `0xf8` and its border at `0x100`.

`SceneTargets_Create` (`0x00bd8580`) makes the shadow maps, one for objects and one for whole scenes, each a depth texture that
the chip compares and filters itself where it can. Beside each it makes a colour texture and surface of one 32-bit float a
pixel (the game's pixel format 14): the map itself on chips without depth textures, and unused elsewhere. The format's
Direct3D meaning, as every other's, is set in `D3D9Device_Construct` (`0x00efd8a0`).
