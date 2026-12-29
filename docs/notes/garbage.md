# Freeing objects nobody uses

Read 2026-12-29 from `Objects_CollectGarbage` (`0x0041da40`), which the game runs about once a minute of play and at level changes.
It marks (`Objects_MarkReachable`, `0x00410e60`) with the picture standing still, unhooks what was not reached, and frees that over the
frames after.

## The mark

- Called with a 64-bit mask of flags that keep an object; all ones keeps every one that is not being destroyed.
- It looks at `g_Objects` from `g_FirstPassingObject` on. An object with flag `0x4000` is kept. One whose isPendingKill says yes gets the
  high flags `0x20000000` and `0x2`. One with a flag of the mask is kept. Any other gets high flag `0x2`: unreachable so far.
- From the kept ones it follows references. Each object reached loses `0x2` and is followed in turn. A reference to an object being
  destroyed is set to null instead. Objects between `g_PermanentObjects` and `g_PermanentObjectsEnd` are passed over.
- isPendingKill has four versions that nearly all classes share: the object's own flag; or an actor's deleted bit; or its owner's answer; or
  its outer's.
- addReferencedObjects is empty in nearly all classes. The others add references the tokens do not tell to the list they are given.

## A class's reference tokens

`UClass.referenceTokens` is made by `UClass_ReadReferenceTokens` the first time a class is met, its superclass's first. A token is 32 bits:
bits 0-7 are how many nested structures end with it, 8-15 its kind, 16-31 the field's offset.

| kind | field | words after it |
|---|---|---|
| 1 | an object | |
| 2 | an object, left alone when it is being destroyed | |
| 3 | an array of objects | |
| 4 | an array of structures, whose own tokens follow | the size of one; then where to go on when it is empty: the distance in bits 8-31, in 0-7 the structures that end inside |
| 5 | a fixed array of structures | the size of one, how many |
| 6 | the end | |
| 7 | a script delegate: an object, then a function's name, cleared with the object | |
