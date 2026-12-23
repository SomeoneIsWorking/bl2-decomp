# Our names

No upstream decomp exists. A name in `config/` is in the game's own files (strings, RTTI, script) or a public SDK
interface the game calls (PhysX, Steamworks, DirectX), or it is ours, from what the thing does. Epic's engine source is
never a source for one, and neither are names another project uses without such evidence.
[Engine anchors](notes/engine-anchors.md) gives the evidence for each engine name.

The port generates its constants from the maps and has no other names for these addresses.
